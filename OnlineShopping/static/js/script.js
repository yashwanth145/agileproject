(function () {
  const fallback = "/static/images/placeholder.svg";

  document.addEventListener(
    "error",
    function (event) {
      const target = event.target;
      if (!target || target.tagName !== "IMG") {
        return;
      }
      if (target.getAttribute("src") === fallback) {
        return;
      }
      target.src = fallback;
    },
    true
  );

  document.querySelectorAll("[data-stepper]").forEach(function (stepper) {
    const input = stepper.querySelector("input");
    if (!input) {
      return;
    }
    stepper.querySelectorAll("[data-step]").forEach(function (button) {
      button.addEventListener("click", function () {
        const step = Number(button.getAttribute("data-step"));
        const min = Number(input.min || 1);
        const max = Number(input.max || min);
        const current = Number(input.value || min);
        const next = Math.min(max, Math.max(min, current + step));
        input.value = String(next);
      });
    });
  });

  const sortField = document.querySelector("[data-auto-submit]");
  if (sortField && sortField.form) {
    sortField.addEventListener("change", function () {
      sortField.form.submit();
    });
  }

  const checkout = document.querySelector("#checkout-form");
  if (checkout) {
    checkout.addEventListener("submit", function () {
      const button = checkout.querySelector("[type='submit']");
      if (!button) {
        return;
      }
      window.setTimeout(function () {
        button.disabled = true;
        button.textContent = "Placing order...";
      }, 0);
    });
  }
})();
