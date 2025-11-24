const user = JSON.parse(localStorage.getItem("user"));

if (!user) {
    window.location.href = "login.html";
}

const blogForm = document.getElementById("blogForm");
const blogsList = document.getElementById("blogsList");

// CREATE BLOG
blogForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const title = document.getElementById("title").value;
    const content = document.getElementById("content").value;

    const response = await fetch("http://127.0.0.1:5000/api/blogs", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            title,
            content,
            user_id: user.id
        })
    });

    if (response.ok) {
        alert("Blog added!");
        blogForm.reset();
        loadBlogs();
    } else {
        alert("Error adding blog");
    }
});

// LOAD ALL BLOGS
async function loadBlogs() {
    const response = await fetch("http://127.0.0.1:5000/api/blogs");
    const blogs = await response.json();

    blogsList.innerHTML = "";

    blogs.forEach(blog => {
        const div = document.createElement("div");
        div.classList.add("blog-card");

        div.innerHTML = `
    <h4>${blog.title}</h4>
    

    <div style="display: flex; justify-content: center; gap: 10px; margin-top: 10px;">
        <button class="btn" onclick="viewBlog(${blog.id})">View</button>
        <button class="btn" onclick="editBlog(${blog.id})">Edit</button>
        <button class="btn delete-btn" onclick="deleteBlog(${blog.id})">Delete</button>
    </div>
`;


        blogsList.appendChild(div);
    });
}

// DELETE BLOG
async function deleteBlog(id) {
    const response = await fetch(`http://127.0.0.1:5000/api/blogs/${id}`, {
        method: "DELETE"
    });

    if (response.ok) {
        alert("Blog deleted!");
        loadBlogs();
    } else {
        alert("Error deleting blog");
    }
}

loadBlogs();

function viewBlog(id) {
    window.location.href = `view_blog.html?id=${id}`;
}

function editBlog(id) {
    window.location.href = `edit_blog.html?id=${id}`;
}

