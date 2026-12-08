// Holofote de mouse: luz que segue o cursor no cenario e dentro de cada painel e cartao.
// So roda em dispositivos com mouse e para quem nao pediu menos animacao.
(function () {
  "use strict";

  var podeEfeito =
    window.matchMedia("(hover: hover) and (pointer: fine)").matches &&
    !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!podeEfeito) return;

  var raiz = document.documentElement;

  // 1) Holofote do cenario: posicao do cursor vai para variaveis CSS, uma vez por quadro.
  var quadro = false;
  var ultimo = null;
  function aplicarHolofote() {
    quadro = false;
    if (!ultimo) return;
    raiz.style.setProperty("--sx", ultimo.clientX + "px");
    raiz.style.setProperty("--sy", ultimo.clientY + "px");
    ultimo = null;
  }
  document.addEventListener(
    "pointermove",
    function (e) {
      ultimo = e;
      if (!quadro) {
        quadro = true;
        requestAnimationFrame(aplicarHolofote);
      }
    },
    { passive: true }
  );

  // 2) Holofote local: a luz dentro de cada painel e cartao acompanha o cursor.
  document.querySelectorAll(".painel, .fluxo li").forEach(function (el) {
    el.addEventListener(
      "pointermove",
      function (e) {
        var r = el.getBoundingClientRect();
        el.style.setProperty("--px", e.clientX - r.left + "px");
        el.style.setProperty("--py", e.clientY - r.top + "px");
      },
      { passive: true }
    );
  });
})();
