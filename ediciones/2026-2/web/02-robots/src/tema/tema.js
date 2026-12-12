// Se carga en <head>: fija el tema antes de pintar y conecta el botón cuando existe.
(() => {
  const raiz = document.documentElement;
  let t = null;
  try { t = localStorage.getItem("tema"); } catch (e) { /* almacenamiento bloqueado */ }
  if (t !== "claro" && t !== "oscuro")
    t = window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches ? "oscuro" : "claro";
  raiz.dataset.tema = t;
  document.addEventListener("DOMContentLoaded", () => {
    const boton = document.getElementById("tema");
    if (!boton) return;
    boton.textContent = raiz.dataset.tema;
    boton.addEventListener("click", () => {
      const nuevo = raiz.dataset.tema === "oscuro" ? "claro" : "oscuro";
      raiz.dataset.tema = boton.textContent = nuevo;
      try { localStorage.setItem("tema", nuevo); } catch (e) { /* sin persistencia */ }
    });
  });
})();
