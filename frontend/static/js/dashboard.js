// Get user from localStorage
const user = JSON.parse(localStorage.getItem("user"));

if (!user) {
    // If no user stored → redirect to login
    window.location.href = "login.html";
}

// Show user name
document.getElementById("userName").textContent = user.name;

// Logout
document.getElementById("logoutBtn").addEventListener("click", () => {
    localStorage.removeItem("user");
    window.location.href = "index.html";
});
