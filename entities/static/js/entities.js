/*
 * JAVASCRIPT behind entities page
 * Author : Ajith kumar CL
 * 28 Sep 2021
 */

$(document).ready(function () {

    // Load Entity details

    loadEntities()

    // Create new entity form submit
    $(document).on ("submit", "#entity_form", function(e){
        e.preventDefault();
        entity_message = document.getElementById('entity_input_alert');

        // Reference : https://stackoverflow.com/questions/4545081/how-to-do-file-upload-using-jquery-serialization
        $.ajax({
            url : 'create_entity',
            type : 'POST',
            datatype: 'JSON',
            data : new FormData(this),
            processData : false,
            contentType : false,
            success: function (data, status){
                showMessage(entity_message, data.result == 'success' ? 'Record Created!' : data.comments,
                            data.result == 'success');
                if (data.result == 'success'){
                    $('#entity_form')[0].reset();
                    loadEntities();
                }
            },
            error: function(xhr, desc, err){
                showMessage(entity_message, 'Request failed (' + xhr.status + ').', false);
            }
        })
    })

    // Button click event for Create new entity
    $(document).on ("click", "#btn_create_entity", function(e){
        e.preventDefault();
        entity_form = document.getElementById('entity_form_div')
        entity_form.removeAttribute('hidden');

        this.setAttribute('hidden',true);
    })

    // Button click for Cancel Event
    $(document).on ("click", "#entity_cancel", function (e){
        create_entity_btn = document.getElementById('btn_create_entity');
        entity_form = document.getElementById('entity_form_div')
        entity_form.setAttribute('hidden',true);
        create_entity_btn.removeAttribute('hidden');
    })

 })

// Function for clearing the alert message after submitting the input data
 function clearMessage(){
    entity_message = document.getElementById('entity_input_alert');
    entity_message.setAttribute('hidden', true);
    }

 function showMessage(element, text, ok){
    $('#entity_input_alert_message').text(text);
    $(element).toggleClass('alert-success', ok).toggleClass('alert-danger', !ok);
    element.removeAttribute('hidden');
    setTimeout (clearMessage, 4000);
 }

 // Function for loading all entity details
 function loadEntities(){
    var cards = $('#entity_cards_span');
    $.ajax({
        url: 'get_entities',
        type: 'GET',
        dataType: 'json',
        success: function (data){
            if (data.result != 'success'){ return; }
            cards.empty();
            data.data.forEach(function(entity){
                // Build the DOM with .text()/.attr() so user input is never parsed as HTML.
                var card = $('<div class="card bg-light mb-2 text-center" style="max-width: 18rem;">');
                if (entity.image){
                    card.append($('<img class="card-img-top">').attr('src', entity.image));
                }
                var body = $('<div class="card-body">');
                body.append($('<h5 class="card-title">').text(entity.name));
                body.append($('<p class="card-text">').text(entity.comments));
                var footer = $('<div class="card-footer bg-transparent">');
                footer.append($('<a class="btn btn-outline-success">Events</a>')
                    .attr('href', '../events/?entity=' + encodeURIComponent(entity.id)));
                body.append(footer);
                card.append(body);
                cards.append(card);
            });
        },
        error: function(){
            cards.text('Could not load entities.');
        }
    })
 }
