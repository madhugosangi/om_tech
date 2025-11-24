document.getElementById("summBtn").addEventListener("click", async () => {
    const response = await fetch("http://127.0.0.1:5000/api/pdf_summary");

    const result = await response.json();

    if (response.ok) {
        document.getElementById("summaryOutput").textContent = result.summary;
    } else {
        alert("Error generating summary");
    }
});
