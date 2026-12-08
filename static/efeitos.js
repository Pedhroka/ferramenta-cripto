// Efeitos de mouse: holofote que segue o cursor e inclinacao (tilt) leve nos paineis.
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

  // 2) Paineis e cartoes: holofote local e inclinacao. A area clicavel acompanha a inclinacao,
  //    porque o navegador calcula o clique sobre a forma transformada.
  document.querySelectorAll(".painel, .fluxo li").forEach(function (el) {
    var inclinacao = el.classList.contains("painel") ? 2.5 : 6;
    el.classList.add("tilt");

    el.addEventListener("pointermove", function (e) {
      var r = el.getBoundingClientRect();
      var x = e.clientX - r.left;
      var y = e.clientY - r.top;
      el.style.setProperty("--px", x + "px");
      el.style.setProperty("--py", y + "px");

      var giroX = (y / r.height - 0.5) * -2 * inclinacao;
      var giroY = (x / r.width - 0.5) * 2 * inclinacao;
      el.style.transform =
        "perspective(900px) rotateX(" + giroX.toFixed(2) + "deg) rotateY(" + giroY.toFixed(2) + "deg)";
    });

    el.addEventListener("pointerleave", function () {
      el.style.transform = "";
    });
  });
})();
