// Interacoes pequenas da interface. Sem dependencias externas.
(function () {
  "use strict";

  // 1) Mostrar o nome e o tamanho do arquivo escolhido e avisar sobre extensao errada.
  document.querySelectorAll('.seletor input[type="file"]').forEach(function (input) {
    var saida = input.closest(".seletor").querySelector(".nome");
    var textoInicial = saida.textContent;

    input.addEventListener("change", function () {
      var arquivo = input.files && input.files[0];
      saida.classList.remove("ok", "aviso");
      if (!arquivo) {
        saida.textContent = textoInicial;
        return;
      }
      var kb = arquivo.size / 1024;
      var tamanho = kb < 1024 ? kb.toFixed(1) + " KB" : (kb / 1024).toFixed(2) + " MB";
      saida.textContent = arquivo.name + " · " + tamanho;

      var aceito = (input.getAttribute("accept") || "").trim();
      if (aceito) {
        var extensao = "." + arquivo.name.split(".").pop().toLowerCase();
        if (extensao !== aceito) {
          saida.classList.add("aviso");
          saida.textContent = arquivo.name + " · esperado um arquivo " + aceito;
          return;
        }
      }
      saida.classList.add("ok");
    });
  });

  // 2) Botao "Copiar" ao lado de cada hash (usa a area de transferencia do navegador).
  document.querySelectorAll("[data-copiar]").forEach(function (botao) {
    botao.addEventListener("click", function () {
      var origem = document.getElementById(botao.getAttribute("data-copiar"));
      if (!origem || !navigator.clipboard) return;
      navigator.clipboard.writeText(origem.textContent.trim()).then(function () {
        var original = botao.textContent;
        botao.textContent = "Copiado";
        setTimeout(function () {
          botao.textContent = original;
        }, 1500);
      });
    });
  });

  // 3) Evita envio duplicado. O botao volta sozinho, porque a cifragem devolve um download
  //    e a pagina nao muda.
  document.querySelectorAll("form").forEach(function (form) {
    form.addEventListener("submit", function () {
      var botao = form.querySelector('button[type="submit"]');
      if (!botao) return;
      var original = botao.textContent;
      botao.disabled = true;
      botao.textContent = "Processando...";
      setTimeout(function () {
        botao.disabled = false;
        botao.textContent = original;
      }, 5000);
    });
  });
})();
