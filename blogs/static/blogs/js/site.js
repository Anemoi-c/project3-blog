/* Small, dependency-free enhancements. The site works without JavaScript. */
(function () {
  "use strict";

  // Dismiss flash messages.
  document.querySelectorAll("[data-dismiss-flash]").forEach(function (button) {
    button.addEventListener("click", function () {
      var flash = button.closest(".flash");
      if (flash) flash.remove();
    });
  });

  // Let the post textarea grow with its content so the whole draft stays visible.
  var textareas = document.querySelectorAll(".field-textarea");

  function autoGrow(field) {
    field.style.height = "auto";
    var minHeight = window.matchMedia("(max-width: 600px)").matches ? 280 : 340;
    var next = Math.max(field.scrollHeight + 2, minHeight);
    field.style.height = Math.min(next, 1100) + "px";
  }

  textareas.forEach(function (field) {
    field.addEventListener("input", function () {
      autoGrow(field);
    });
    autoGrow(field);
  });

  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(function () {
      textareas.forEach(autoGrow);
    });
  }

  window.addEventListener("resize", function () {
    textareas.forEach(autoGrow);
  });

  // Live character / word counters for the editor fields.
  document.querySelectorAll("[data-counter-for]").forEach(function (counter) {
    var field = document.getElementById(counter.getAttribute("data-counter-for"));
    if (!field) return;

    var max = parseInt(counter.getAttribute("data-max") || "0", 10);
    var isTextarea = field.tagName === "TEXTAREA";

    function update() {
      var value = field.value;
      if (isTextarea) {
        var words = value.trim() ? value.trim().split(/\s+/).length : 0;
        counter.textContent = words + (words === 1 ? " word" : " words") + " · " + value.length + " characters";
      } else {
        var count = value.length;
        counter.textContent = max ? count + " / " + max : String(count);
        counter.classList.toggle("is-near", max > 0 && count > max * 0.9);
      }
    }

    field.addEventListener("input", update);
    update();
  });

  // Mark invalid inputs for assistive technology.
  document.querySelectorAll(".has-error .field-input").forEach(function (field) {
    field.setAttribute("aria-invalid", "true");
  });
})();
