document.getElementById("pdfForm").addEventListener("submit", async (e) => {
    e.preventDefault();

    const fileInput = document.getElementById("pdfFile");
    const file = fileInput.files[0];

    if (!file) {
        alert("Please choose a PDF file");
        return;
    }

    const formData = new FormData();
    formData.append("pdf", file);

    const response = await fetch("http://127.0.0.1:5000/api/upload_pdf", {
        method: "POST",
        body: formData
    });

    const result = await response.json();

    if (response.ok) {
        document.getElementById("fileStatus").textContent =
            `Uploaded: ${result.filename}`;
    } else {
        alert("Upload failed");
    }
});
