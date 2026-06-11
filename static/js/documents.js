API.guard();

let currentDocs = [];

async function loadDocs(category = "notes") {
  const list = document.getElementById("list");

  list.innerHTML = '<p class="loading-text">Loading documents</p>';

  try {
    const docs = await API.get(`/api/documents/?category=${category}`);

    currentDocs = docs;

    if (!docs.length) {
      list.innerHTML = `
        <div class="card">
          <p>No ${category} generated yet.</p>
        </div>
      `;
      return;
    }

    list.innerHTML = docs.map((doc, index) => `
      <div class="card">

        <h2>${doc.title || "Untitled Document"}</h2>

        <p>
          <b>Type:</b>
          ${doc.document_type || category}
        </p>

        <p>
          <b>Created:</b>
          ${doc.created_at || ""}
        </p>

        <pre>${doc.content || ""}</pre>

        <button
          class="btn btn-primary"
          onclick="downloadPDF(${index})"
        >
          Download PDF
        </button>

      </div>
    `).join("");

  } catch (err) {
    list.innerHTML = `
      <div class="card">
        <p>Failed to load ${category}.</p>
        <pre>${err.message}</pre>
      </div>
    `;
  }
}

async function downloadPDF(index) {
  const doc = currentDocs[index];

  if (!doc) {
    alert("Document not found.");
    return;
  }

  const token = localStorage.getItem("ve_token");

  if (!token) {
    alert("Please login again.");
    return;
  }

  try {
    const res = await fetch(
      `/api/documents/${doc.id}/download?fmt=pdf`,
      {
        method: "GET",
        headers: {
          Authorization: "Bearer " + token
        }
      }
    );

    if (!res.ok) {
      alert("Download failed. Please login again.");
      return;
    }

    const blob = await res.blob();

    const url = window.URL.createObjectURL(blob);

    const safeTitle = (doc.title || "document")
      .replace(/[^a-zA-Z0-9]/g, "_")
      .toLowerCase();

    const a = document.createElement("a");
    a.href = url;
    a.download = `${safeTitle}.pdf`;

    document.body.appendChild(a);
    a.click();
    a.remove();

    window.URL.revokeObjectURL(url);

  } catch (err) {
    alert("Download failed.");
    console.error(err);
  }
}