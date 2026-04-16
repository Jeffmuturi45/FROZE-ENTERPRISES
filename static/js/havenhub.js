/* ============================================================
   HAVENHUB — Main JavaScript
   Uses: jQuery, jQuery UI Autocomplete, Bootstrap 5
============================================================ */

$(document).ready(function () {

  /* --------------------------------------------------
     1. LOCATION AUTOCOMPLETE (Hero Search)
     Fetches suggestions from our backend endpoint
  -------------------------------------------------- */
  if ($('#id_location_search').length) {
    $('#id_location_search').autocomplete({
      source: function (request, response) {
        $.ajax({
          url: '/api/location-suggest/',
          data: { q: request.term },
          dataType: 'json',
          success: function (data) {
            response(data);
          },
          error: function () {
            response([]);
          }
        });
      },
      minLength: 2,
      delay: 300,
      select: function (event, ui) {
        $('#id_location_search').val(ui.item.value);
        return false;
      }
    }).autocomplete('instance')._renderItem = function (ul, item) {
      return $('<li>')
        .append('<div><i class="fa-solid fa-location-dot me-2" style="color:#7C3AED"></i>' + item.label + '</div>')
        .appendTo(ul);
    };
  }

  /* --------------------------------------------------
     2. AUTO-DISMISS TOASTS
     Alpine handles most of this but fallback here
  -------------------------------------------------- */
  setTimeout(function () {
    $('.hh-toast').fadeOut(500);
  }, 5000);

  /* --------------------------------------------------
     3. NAVBAR SCROLL SHADOW
  -------------------------------------------------- */
  $(window).on('scroll', function () {
    if ($(this).scrollTop() > 20) {
      $('.hh-navbar').addClass('scrolled');
    } else {
      $('.hh-navbar').removeClass('scrolled');
    }
  });

  /* --------------------------------------------------
     4. ANIMATE ELEMENTS ON SCROLL
     Simple fade-in for .hh-animate elements
  -------------------------------------------------- */
  function checkVisible() {
    $('.hh-animate:not(.animated)').each(function () {
      var elementTop = $(this).offset().top;
      var viewportBottom = $(window).scrollTop() + $(window).height();
      if (elementTop < viewportBottom - 60) {
        $(this).addClass('animated');
      }
    });
  }
  $(window).on('scroll', checkVisible);
  checkVisible(); // run on load

  /* --------------------------------------------------
     5. HOUSE FILTER FORM — auto-submit on select change
  -------------------------------------------------- */
  $('#houseFilterForm select').on('change', function () {
    $('#houseFilterForm').submit();
  });

  /* --------------------------------------------------
     6. IMAGE PREVIEW on file input
  -------------------------------------------------- */
  $(document).on('change', '.hh-img-input', function () {
    var file = this.files[0];
    if (file) {
      var reader = new FileReader();
      reader.onload = function (e) {
        $('.hh-img-preview').attr('src', e.target.result).show();
      };
      reader.readAsDataURL(file);
    }
  });

});