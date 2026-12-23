"""Create a demo user with realistic dummy data: ``manage.py seed_demo USER PASSWORD``."""
import io
import random
from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from PIL import Image, ImageDraw

from accounts.models import get_profile
from common.images import make_thumbnail, random_name
from entities.models import Entity
from events.models import Event, EventImage, Tag

TAGS = {
    'milestone': '#f59e0b', 'health': '#10b981', 'family': '#ec4899', 'travel': '#0ea5e9',
    'celebration': '#a855f7', 'maintenance': '#64748b', 'learning': '#6366f1', 'outdoors': '#22c55e',
}

# name, group, details, [(days ago, title, details, [tags], photos)]
COLLECTIONS = [
    ('Emma', 'People', 'Our daughter. Milestones, school days and little moments.', [
        (700, 'Took first steps', 'Three wobbly steps across the living room.', ['milestone', 'family'], 2),
        (520, 'First day at nursery', 'Brave face, a few tears at the gate.', ['milestone'], 1),
        (400, 'Learned to ride a bike', 'No stabilisers! Dad ran behind for an hour.', ['milestone', 'outdoors'], 3),
        (310, 'Lost first tooth', 'Tooth fairy left a shiny coin.', ['milestone', 'health'], 1),
        (210, 'Dance recital', 'Danced as a butterfly. Standing ovation from Grandma.', ['celebration', 'family'], 4),
        (120, 'Swimming badge', 'Completed 25 metres.', ['milestone', 'outdoors'], 1),
        (45, 'Seventh birthday', 'Garden party with twelve friends and a unicorn cake.', ['celebration', 'family'], 5),
        (9, 'School science fair', 'Volcano project won second place.', ['learning'], 2),
    ]),
    ('Max the Dog', 'Pets', 'Golden retriever, adopted as a puppy.', [
        (900, 'Came home', 'Eight weeks old and already chewing slippers.', ['milestone', 'family'], 2),
        (860, 'First vet visit', 'Vaccinations done, very brave.', ['health'], 0),
        (700, 'Puppy training class', 'Learned sit and paw.', ['learning'], 1),
        (520, 'First beach trip', 'Discovered waves. Refused to leave.', ['outdoors', 'travel'], 3),
        (300, 'Annual check-up', 'Healthy weight, teeth look great.', ['health'], 0),
        (150, 'Got a new bed', 'Ignored it and slept in the box.', [], 1),
        (60, 'Second birthday', 'Peanut butter cake.', ['celebration'], 2),
        (14, 'Booster shots', 'All up to date.', ['health'], 0),
    ]),
    ('Luna the Cat', 'Pets', 'Rescue cat with strong opinions.', [
        (600, 'Adopted from shelter', 'Hid under the sofa for two days.', ['milestone'], 1),
        (400, 'Dental cleaning', 'Slept all afternoon afterwards.', ['health'], 0),
        (180, 'Climbed the bookshelf', 'Knocked over three plants.', [], 2),
        (30, 'New scratching post', 'Loved the box more.', [], 1),
    ]),
    ('Honda Civic', 'Things', 'Daily driver since 2022.', [
        (800, 'Bought the car', 'Pearl white, 12,000 km on the clock.', ['milestone'], 2),
        (640, 'First service', 'Oil and filter change.', ['maintenance'], 0),
        (460, 'New tyres', 'All four replaced before the monsoon.', ['maintenance'], 1),
        (280, 'Road trip to the coast', '640 km, one wrong turn.', ['travel', 'outdoors'], 4),
        (130, 'Battery replaced', 'Started struggling on cold mornings.', ['maintenance'], 0),
        (20, 'Insurance renewed', 'Switched to a cheaper plan.', [], 0),
    ]),
    ('Backyard Garden', 'Home', 'Vegetables, herbs and one stubborn lemon tree.', [
        (500, 'Built raised beds', 'Four beds, cedar wood.', ['milestone', 'outdoors'], 3),
        (470, 'Planted tomatoes', 'Cherry and beefsteak.', ['outdoors'], 1),
        (380, 'First harvest', 'Two kilos of tomatoes!', ['celebration'], 2),
        (250, 'Lemon tree arrived', 'Potted, south-facing corner.', ['outdoors'], 1),
        (90, 'Composting started', 'Kitchen scraps finally put to use.', ['learning'], 0),
        (25, 'Spring planting', 'Basil, mint, courgettes.', ['outdoors'], 2),
    ]),
    ('Kitchen Renovation', 'Home', 'Six weeks of dust, delivered on time (almost).', [
        (260, 'Design approved', 'Shaker cabinets, quartz top.', ['milestone'], 2),
        (240, 'Demolition day', 'Old cupboards out in an afternoon.', [], 3),
        (215, 'New plumbing', 'Sink moved under the window.', ['maintenance'], 1),
        (190, 'Cabinets installed', 'Almost perfect fit.', ['milestone'], 3),
        (175, 'Finished!', 'First home-cooked dinner in the new kitchen.', ['celebration'], 4),
    ]),
    ('Japan Trip', 'Travel', 'Two weeks across Tokyo, Kyoto and Osaka.', [
        (330, 'Flights booked', 'Found a good deal in March.', ['travel'], 0),
        (300, 'Landed in Tokyo', 'Jet-lagged but thrilled.', ['travel', 'milestone'], 3),
        (297, 'Day trip to Nikko', 'Temples among the cedar trees.', ['travel', 'outdoors'], 4),
        (293, 'Kyoto bamboo grove', 'Early morning, almost no crowds.', ['travel', 'outdoors'], 3),
        (290, 'Street food in Osaka', 'Takoyaki until we could not move.', ['travel'], 2),
        (287, 'Flew home', 'Suitcase heavier by eight kilos.', ['travel'], 1),
    ]),
    ('Fitness Journey', 'Health', 'From couch to 10K.', [
        (365, 'Joined the gym', 'New year, new routine.', ['health', 'milestone'], 0),
        (300, 'First 5K', 'Finished in 34 minutes.', ['health', 'milestone'], 2),
        (210, 'Hit a plateau', 'Changed the training plan.', ['health'], 0),
        (120, 'Ran 8K without stopping', 'Felt unstoppable.', ['health', 'outdoors'], 1),
        (40, 'First 10K race', 'Official time: 58:12.', ['health', 'celebration', 'milestone'], 3),
    ]),
    ('Grandpa Joe', 'People', 'Stories and visits.', [
        (400, 'Eightieth birthday', 'Four generations around one table.', ['celebration', 'family'], 4),
        (180, 'Fishing weekend', 'Caught nothing, laughed a lot.', ['outdoors', 'family'], 2),
        (35, 'Recorded his stories', 'An hour about his first job.', ['family', 'learning'], 0),
    ]),
]

PALETTES = [
    ((255, 94, 98), (255, 195, 113)), ((67, 206, 162), (24, 90, 157)), ((142, 45, 226), (74, 0, 224)),
    ((252, 74, 26), (247, 183, 51)), ((17, 153, 142), (56, 239, 125)), ((236, 64, 122), (255, 138, 101)),
    ((52, 152, 219), (155, 89, 182)), ((44, 62, 80), (76, 161, 175)),
]


def make_image(label, rng, size=(1200, 800)):
    """A gradient picture with soft shapes and a caption, so the demo looks varied."""
    start, end = rng.choice(PALETTES)
    w, h = size
    img = Image.new('RGB', size)
    px = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        px.line([(0, y), (w, y)], fill=tuple(int(start[i] + (end[i] - start[i]) * t) for i in range(3)))
    overlay = Image.new('RGBA', size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for _ in range(6):
        r = rng.randint(80, 260)
        x, y = rng.randint(0, w), rng.randint(0, h)
        od.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rng.randint(25, 70)))
    img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
    ImageDraw.Draw(img).text((40, h - 60), f'Demo photo - {label}', fill=(255, 255, 255))
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG', quality=88)
    return buffer.getvalue()


class Command(BaseCommand):
    help = 'Create a demo user with dummy collections, moments, tags and photos.'

    def add_arguments(self, parser):
        parser.add_argument('username')
        parser.add_argument('password')
        parser.add_argument('--display-name', default='')

    def handle(self, *args, username, password, display_name, **options):
        User = get_user_model()
        if User.objects.filter(username__iexact=username).exists():
            raise CommandError(f'User "{username}" already exists; nothing changed.')
        rng = random.Random(42)
        today = date.today()
        user = User.objects.create_user(username=username, password=password)
        profile = get_profile(user)
        profile.display_name = display_name or username
        profile.save()

        tags = {n: Tag.objects.create(user=user, name=n, color=c) for n, c in TAGS.items()}
        counts = {'entities': 0, 'events': 0, 'images': 0}
        position_seed = 0

        for name, group, details, moments in COLLECTIONS:
            first = today - timedelta(days=max(m[0] for m in moments) + 5)
            cover = default_storage.save(f'entities/{random_name(".jpg")}', ContentFile(make_image(name, rng, (900, 900))))
            entity = Entity.objects.create(
                user=user, EntityName=name[:20], category=group, Comments=details,
                CreatedDate=first, UpdatedDate=today, ImageFileName=cover.split('/')[-1],
            )
            counts['entities'] += 1
            for days_ago, title, text, tag_names, photos in moments:
                event = Event.objects.create(entity=entity, EventDate=today - timedelta(days=days_ago),
                                             EventName=title[:25], Comments=text)
                event.tags.set([tags[t] for t in tag_names])
                counts['events'] += 1
                for pos in range(photos):
                    position_seed += 1
                    content = ContentFile(make_image(f'{title} {pos + 1}', rng), name=random_name('.jpg'))
                    thumb = make_thumbnail(content)
                    content.seek(0)
                    EventImage.objects.create(event=event, image=content, thumbnail=thumb,
                                              size=content.size, position=pos)
                    counts['images'] += 1

        # Something in "Recently deleted" so that screen has content too.
        gone = Entity.objects.create(user=user, EntityName='Old Bicycle', category='Things',
                                     Comments='Sold last month.', CreatedDate=today - timedelta(days=400),
                                     UpdatedDate=today, deleted_at=timezone.now() - timedelta(days=3))
        Event.objects.create(entity=gone, EventDate=today - timedelta(days=380), EventName='Bought second-hand')
        entity = Entity.objects.get(user=user, EntityName='Honda Civic')
        Event.objects.create(entity=entity, EventDate=today - timedelta(days=70), EventName='Wrong entry',
                             Comments='Added by mistake.', deleted_at=timezone.now() - timedelta(days=1))

        self.stdout.write(self.style.SUCCESS(
            f'Created "{username}" with {counts["entities"]} collections, {counts["events"]} moments, '
            f'{counts["images"]} photos, {len(tags)} tags (+ 1 deleted collection, 1 deleted moment).'))
