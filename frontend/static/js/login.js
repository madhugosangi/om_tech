document.getElementById("loginForm").addEventListener("submit", async (e) => {
    e.preventDefault();

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    const response = await fetch("http://127.0.0.1:5000/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
    });

    const data = await response.json();
    const msg = document.getElementById("msg");

    if (response.ok) {
        msg.style.color = "green";
        msg.textContent = "Login successful! Redirecting...";

        // store user session
        localStorage.setItem("user", JSON.stringify(data.user));

        setTimeout(() => {
            window.location.href = "dashboard.html";
        }, 1500);
    } else {
        msg.style.color = "red";
        msg.textContent = data.error;
    }
});
