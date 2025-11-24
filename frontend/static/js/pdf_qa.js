document.getElementById("askBtn").addEventListener("click", async () => {
    const question = document.getElementById("question").value;

    if (!question) {
        alert("Please type a question");
        return;
    }

    const response = await fetch("http://127.0.0.1:5000/api/pdf_qa", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ question })
    });

    const result = await response.json();

    if (response.ok) {
        document.getElementById("answer").textContent = result.answer;
    } else {
        alert("Error: " + result.error);
    }
});
