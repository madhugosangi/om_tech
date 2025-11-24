document.getElementById("searchBtn").addEventListener("click", async () => {
    const keyword = document.getElementById("keyword").value.trim();

    if (!keyword) {
        alert("Please enter a keyword");
        return;
    }

    const res = await fetch("http://127.0.0.1:5000/api/google_search", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ query: keyword })
    });

    const data = await res.json();
    const resultsDiv = document.getElementById("results");
    resultsDiv.innerHTML = "";

    if (res.ok && data.results.length > 0) {
        data.results.forEach((item, index) => {
            const div = document.createElement("div");

            // ⭐ FIX: add wrap styles here
            div.style = "padding:10px;border:1px solid #ccc;margin:8px 0; word-wrap:break-word; overflow-wrap:break-word;";

            div.innerHTML = `
                <p><strong>${index + 1}. ${item.title}</strong></p>
                <a href="${item.link}" target="_blank">${item.link}</a>
            `;
            resultsDiv.appendChild(div);
        });
    } else {
        resultsDiv.innerHTML = "<p>No results found.</p>";
    }
});
