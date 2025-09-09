const form = document.getElementById("matcherForm");
const resultDiv = document.getElementById("result");

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const jobFile = document.getElementById("jobDescription").files[0];
  const resumeFile = document.getElementById("resume").files[0];

  if (!jobFile || !resumeFile) {
    resultDiv.textContent = "Please upload both PDFs!";
    return;
  }

  const formData = new FormData();
  formData.append("job_description", jobFile);
  formData.append("resume", resumeFile);

  resultDiv.textContent = "Calculating match...";

  try {
    const response = await fetch("/match", {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      throw new Error("Error connecting to backend");
    }

    const data = await response.json();
    resultDiv.textContent = `Match Percentage: ${data.match_percentage}%`;
  } catch (error) {
    resultDiv.textContent = "Error: " + error.message;
  }
});
