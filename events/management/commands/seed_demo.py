"""Create a demo user with realistic dummy data: ``manage.py seed_demo USER PASSWORD``."""
from pathlib import Path
from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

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

PHOTO_DIR = Path(settings.BASE_DIR) / 'demo_assets'
PHOTO_FOLDERS = {
    'Emma': 'emma', 'Max the Dog': 'max', 'Luna the Cat': 'luna', 'Honda Civic': 'civic',
    'Backyard Garden': 'garden', 'Kitchen Renovation': 'kitchen', 'Japan Trip': 'japan',
    'Fitness Journey': 'fitness', 'Grandpa Joe': 'grandpa',
}
# Downloaded files that do not suit the story (see demo_assets/CREDITS.txt).
SKIP_PHOTOS = {
    'emma/03.jpg', 'emma/07.jpg', 'emma/09.jpg', 'emma/10.jpg', 'max/07.jpg', 'civic/07.jpg',
    'garden/04.jpg', 'garden/07.jpg', 'garden/08.jpg', 'kitchen/03.jpg', 'kitchen/04.jpg', 'kitchen/06.jpg',
    'grandpa/01.jpg', 'grandpa/03.jpg', 'grandpa/06.jpg', 'grandpa/07.jpg',
}


# Which downloaded photo suits which moment (see demo_assets/CREDITS.txt). Moments not listed get no photo.
MOMENT_PHOTOS = {
    'Took first steps': ['emma/05'], 'Learned to ride a bike': ['emma/01', 'emma/02'], 'Seventh birthday': ['emma/04'],
    'School science fair': ['emma/08'], 'Swimming badge': ['emma/11', 'emma/12'],
    'Came home': ['max/01', 'max/02'], 'First beach trip': ['max/03', 'max/04'], 'Second birthday': ['max/08'],
    'Puppy training class': ['max/05'], 'Got a new bed': ['max/06'],
    'Adopted from shelter': ['luna/02'], 'Climbed the bookshelf': ['luna/05', 'luna/06'],
    'New scratching post': ['luna/03', 'luna/04'], 'Dental cleaning': ['luna/07'],
    'Bought the car': ['civic/01', 'civic/02'], 'New tyres': ['civic/03', 'civic/04'],
    'Battery replaced': ['civic/05', 'civic/06'], 'Road trip to the coast': ['civic/08'],
    'Built raised beds': ['garden/01', 'garden/02'], 'Planted tomatoes': ['garden/05'], 'First harvest': ['garden/03'],
    'Composting started': ['garden/09', 'garden/10'], 'Spring planting': ['garden/06'],
    'Demolition day': ['kitchen/01'], 'Cabinets installed': ['kitchen/02'], 'Finished!': ['kitchen/05'],
    'Landed in Tokyo': ['japan/01', 'japan/02'], 'Kyoto bamboo grove': ['japan/03', 'japan/04'],
    'Street food in Osaka': ['japan/05', 'japan/06'], 'Flew home': ['japan/07'], 'Flights booked': ['japan/08'],
    'Joined the gym': ['fitness/01', 'fitness/02'], 'First 5K': ['fitness/04'], 'First 10K race': ['fitness/03'],
    'Ran 8K without stopping': ['fitness/06'],
    'Eightieth birthday': ['grandpa/04', 'grandpa/05'], 'Recorded his stories': ['grandpa/02'],
}


def photo_pool(name):
    folder = PHOTO_FOLDERS.get(name)
    if not folder:
        return []
    return [f for f in sorted((PHOTO_DIR / folder).glob('*.jpg')) if f'{folder}/{f.name}' not in SKIP_PHOTOS]


class Command(BaseCommand):
    help = 'Create a demo user with dummy collections, moments, tags and photos.'

    def add_arguments(self, parser):
        parser.add_argument('username')
        parser.add_argument('password')
        parser.add_argument('--display-name', default='')
        parser.add_argument('--replace-photos', action='store_true',
                            help='for an existing demo user: swap its photos for those in demo_assets/')

    def handle(self, *args, username, password, display_name, replace_photos, **options):
        User = get_user_model()
        existing = User.objects.filter(username__iexact=username).first()
        if existing and replace_photos:
            self.clear_photos(existing)
            n = self.attach_photos(existing)
            self.stdout.write(self.style.SUCCESS(f'Replaced photos for "{username}": {n} photos attached.'))
            return
        if existing:
            raise CommandError(f'User "{username}" already exists; nothing changed.')
        today = date.today()
        user = User.objects.create_user(username=username, password=password)
        profile = get_profile(user)
        profile.display_name = display_name or username
        profile.save()

        tags = {n: Tag.objects.create(user=user, name=n, color=c) for n, c in TAGS.items()}
        counts = {'entities': 0, 'events': 0, 'images': 0}

        for name, group, details, moments in COLLECTIONS:
            first = today - timedelta(days=max(m[0] for m in moments) + 5)
            entity = Entity.objects.create(
                user=user, EntityName=name[:20], category=group, Comments=details,
                CreatedDate=first, UpdatedDate=today,
            )
            counts['entities'] += 1
            for days_ago, title, text, tag_names, photos in moments:
                event = Event.objects.create(entity=entity, EventDate=today - timedelta(days=days_ago),
                                             EventName=title[:25], Comments=text)
                event.tags.set([tags[t] for t in tag_names])
                counts['events'] += 1
        # Something in "Recently deleted" so that screen has content too.
        gone = Entity.objects.create(user=user, EntityName='Old Bicycle', category='Things',
                                     Comments='Sold last month.', CreatedDate=today - timedelta(days=400),
                                     UpdatedDate=today, deleted_at=timezone.now() - timedelta(days=3))
        Event.objects.create(entity=gone, EventDate=today - timedelta(days=380), EventName='Bought second-hand')
        entity = Entity.objects.get(user=user, EntityName='Honda Civic')
        Event.objects.create(entity=entity, EventDate=today - timedelta(days=70), EventName='Wrong entry',
                             Comments='Added by mistake.', deleted_at=timezone.now() - timedelta(days=1))

        counts['images'] = self.attach_photos(user)
        self.stdout.write(self.style.SUCCESS(
            f'Created "{username}" with {counts["entities"]} collections, {counts["events"]} moments, '
            f'{counts["images"]} photos, {len(tags)} tags (+ 1 deleted collection, 1 deleted moment).'))

    def attach_photos(self, user):
        """Give a collection its cover and its moments photos from demo_assets/ (real photos only)."""
        added = 0
        for name, _group, _details, moments in COLLECTIONS:
            pool = photo_pool(name)
            # istartswith so a collection renamed in the UI ("Emma" -> "Emma John") still matches
            entity = Entity.objects.filter(user=user, EntityName__istartswith=name[:20], deleted_at=None).first()
            if not pool or entity is None:
                continue
            with pool[0].open('rb') as fh:
                entity.ImageFileName = default_storage.save(f'entities/{random_name(".jpg")}', ContentFile(fh.read())).split('/')[-1]
            entity.save(update_fields=['ImageFileName'])
            for _days, title, _text, _tags, _wanted in moments:
                event = Event.objects.filter(entity=entity, EventName=title[:25], deleted_at=None).first()
                for pos, key in enumerate(MOMENT_PHOTOS.get(title, [])):
                    file = PHOTO_DIR / f'{key}.jpg'
                    if event is None or not file.exists():
                        continue
                    data = file.read_bytes()
                    content = ContentFile(data, name=random_name('.jpg'))
                    thumb = make_thumbnail(content)
                    content.seek(0)
                    EventImage.objects.create(event=event, image=content, thumbnail=thumb, size=len(data), position=pos)
                    added += 1
        return added

    def clear_photos(self, user):
        for img in EventImage.objects.filter(event__entity__user=user):
            img.image.delete(save=False)
            img.thumbnail.delete(save=False)
            img.delete()
        for entity in Entity.objects.filter(user=user).exclude(ImageFileName='').exclude(ImageFileName=None):
            default_storage.delete(f'entities/{entity.ImageFileName}')
            entity.ImageFileName = ''
            entity.save(update_fields=['ImageFileName'])
