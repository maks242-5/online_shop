// TEMA — общий JS для интерактивных элементов интерфейса.
// Никаких фреймворков: чистый DOM, чтобы шаблоны Jinja оставались простыми.

document.addEventListener("DOMContentLoaded", () => {
  initFlashAutoDismiss();
  initQtySteppers();
  initGallery();
  initStarRating();
});

/* Автоматически скрывать флеш-сообщения через 5 секунд */
function initFlashAutoDismiss() {
  document.querySelectorAll(".flash").forEach((el) => {
    setTimeout(() => {
      el.style.transition = "opacity .4s ease";
      el.style.opacity = "0";
      setTimeout(() => el.remove(), 400);
    }, 5000);
  });
}

/* Степперы количества: <div class="qty-stepper"><button data-step="-1">-</button>
   <input type="number"><button data-step="1">+</button></div> */
function initQtySteppers() {
  document.querySelectorAll(".qty-stepper").forEach((stepper) => {
    const input = stepper.querySelector("input");
    stepper.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        const step = parseInt(btn.dataset.step, 10);
        const max = parseInt(input.max || "9999", 10);
        const min = parseInt(input.min || "1", 10);
        let value = parseInt(input.value || "1", 10) + step;
        value = Math.max(min, Math.min(max, value));
        input.value = value;
        input.dispatchEvent(new Event("change"));
      });
    });
  });
}

/* Галерея товара: клик по миниатюре меняет главное изображение */
function initGallery() {
  const main = document.querySelector("[data-gallery-main]");
  if (!main) return;
  document.querySelectorAll("[data-gallery-thumb]").forEach((thumb) => {
    thumb.addEventListener("click", () => {
      main.src = thumb.dataset.galleryThumb;
      document.querySelectorAll("[data-gallery-thumb]").forEach((t) => t.classList.remove("active"));
      thumb.classList.add("active");
    });
  });
}

/* Виджет оценки звёздами в форме отзыва */
function initStarRating() {
  const wrap = document.querySelector("[data-star-input]");
  if (!wrap) return;
  const hidden = wrap.querySelector("input[type=hidden]");
  const stars = wrap.querySelectorAll("[data-star]");

  function paint(value) {
    stars.forEach((s) => {
      s.classList.toggle("is-active", parseInt(s.dataset.star, 10) <= value);
    });
  }

  stars.forEach((star) => {
    star.addEventListener("click", () => {
      hidden.value = star.dataset.star;
      paint(parseInt(star.dataset.star, 10));
    });
    star.addEventListener("mouseenter", () => paint(parseInt(star.dataset.star, 10)));
  });
  wrap.addEventListener("mouseleave", () => paint(parseInt(hidden.value || "0", 10)));
}

/* Выбор варианта товара (цвет/размер) на странице товара.
   variantMap приходит из inline-скрипта в шаблоне product_detail.html */
function selectVariant(variantMap) {
  const colorInputs = document.querySelectorAll("input[name=opt_color]");
  const sizeInputs = document.querySelectorAll("input[name=opt_size]");
  const hiddenVariant = document.querySelector("input[name=variant_id]");
  const stockLabel = document.querySelector("[data-stock-label]");
  const addBtn = document.querySelector("[data-add-to-cart-btn]");

  function currentSelection() {
    const color = document.querySelector("input[name=opt_color]:checked");
    const size = document.querySelector("input[name=opt_size]:checked");
    return {
      color: color ? color.value : null,
      size: size ? size.value : null,
    };
  }

  function update() {
    const { color, size } = currentSelection();
    const key = `${color || ""}|${size || ""}`;
    const variant = variantMap[key];

    if (variant) {
      hiddenVariant.value = variant.id;
      if (variant.stock > 0) {
        stockLabel.textContent = variant.stock <= 3 ? `Осталось ${variant.stock} шт.` : "В наличии";
        stockLabel.classList.remove("out");
        addBtn.disabled = false;
      } else {
        stockLabel.textContent = "Нет в наличии";
        stockLabel.classList.add("out");
        addBtn.disabled = true;
      }
    } else {
      hiddenVariant.value = "";
      stockLabel.textContent = "Выберите параметры товара";
      addBtn.disabled = true;
    }
  }

  [...colorInputs, ...sizeInputs].forEach((input) => input.addEventListener("change", update));
  update();
}
