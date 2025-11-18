document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("formOperacion");
  const resultadoDiv = document.getElementById("resultado");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    resultadoDiv.classList.add("d-none");
    resultadoDiv.classList.remove("alert-success", "alert-danger");
    resultadoDiv.textContent = "";

    const expresion = document.getElementById("expresion").value.trim();
    if (!expresion) {
      resultadoDiv.classList.remove("d-none");
      resultadoDiv.classList.add("alert-danger");
      resultadoDiv.textContent = "Por favor, escribe una expresión.";
      return;
    }

    try {
      // Obtiene IP pública del cliente llamando a un servicio externo
      const ipResponse = await fetch("https://api.ipify.org?format=json");
      const ipData = await ipResponse.json();
      const ipPublica = ipData.ip;

      // Llamada a tu API en AWS (que se conectará con n8n / BD / OpenAI)
      const apiResponse = await fetch("https://TU_API_AWS/api/operacion", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          operacion: expresion,
          ip_publica: ipPublica
        })
      });

      const data = await apiResponse.json();

      if (apiResponse.ok) {
        resultadoDiv.classList.remove("d-none");
        resultadoDiv.classList.add("alert-success");
        resultadoDiv.textContent = `Resultado: ${data.resultado}  |  Mensaje IA: ${data.mensaje_ia || "N/A"}`;
      } else {
        throw new Error(data.detail || "Error en la API");
      }
    } catch (error) {
      console.error(error);
      resultadoDiv.classList.remove("d-none");
      resultadoDiv.classList.add("alert-danger");
      resultadoDiv.textContent = "Ocurrió un error al procesar la operación.";
    }
  });
});
