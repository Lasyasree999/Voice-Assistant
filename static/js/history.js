API.guard();

function getMainContent(actions) {
  if (!actions || !actions.length) return "No output available";

  const first = actions[0];

  return (
    first.content ||
    first.body ||
    first.description ||
    JSON.stringify(actions, null, 2)
  );
}

function getFileName(item) {
  const type = item.detected_intent || "action";
  const date = item.created_at ? item.created_at.split("T")[0] : "history";
  return `${type}_${date}.txt`;
}

async function loadHistory() {
  const list = document.getElementById("list");
  list.innerHTML = '<p class="loading-text">Loading history</p>';

  try {
    const rows = await API.get("/api/voice/history");

    if (!rows.length) {
      list.innerHTML = `
        <div class="card">
          <p>No history saved yet.</p>
        </div>
      `;
      return;
    }

    list.innerHTML = rows.map((item, index) => {
      const actions = item.actions_taken || [];
      const fileName = getFileName(item);
      const content = getMainContent(actions);

      return `
        <div class="card history-file-card">
          <h3>📄 ${fileName}</h3>

          <p><b>Command:</b> ${item.raw_text}</p>
          <p><b>Intent:</b> ${item.detected_intent}</p>
          <p><b>Created:</b> ${item.created_at || ""}</p>

          <button class="btn btn-primary" onclick="openHistoryOutput(${index})">
            Open Full Output
          </button>

          <button class="btn" onclick="downloadHistoryFile(${index})">
            Download TXT
          </button>
        </div>
      `;
    }).join("");

    window.historyRows = rows;

  } catch (err) {
    list.innerHTML = `
      <div class="card">
        <p>Failed to load history.</p>
        <pre>${err.message}</pre>
      </div>
    `;
  }
}

function openHistoryOutput(index) {
  const item = window.historyRows[index];
  const actions = item.actions_taken || [];
  const content = getMainContent(actions);

  const popup = window.open("", "_blank");

  popup.document.write(`
    <html>
      <head>
        <title>History Output</title>
        <style>
          body {
            font-family: Arial, sans-serif;
            background: #0b1020;
            color: white;
            padding: 30px;
            line-height: 1.6;
          }

          pre {
            white-space: pre-wrap;
            background: #111827;
            padding: 20px;
            border-radius: 12px;
          }

          h1 {
            color: #a78bfa;
          }
        </style>
      </head>

      <body>
        <h1>${getFileName(item)}</h1>

        <p><b>Original Command:</b> ${item.raw_text}</p>
        <p><b>Intent:</b> ${item.detected_intent}</p>
        <p><b>Created:</b> ${item.created_at || ""}</p>

        <h2>Generated Output</h2>
        <pre>${content}</pre>
      </body>
    </html>
  `);

  popup.document.close();
}

function downloadHistoryFile(index) {
  const item = window.historyRows[index];
  const actions = item.actions_taken || [];
  const content = getMainContent(actions);

  const text = `
File: ${getFileName(item)}

Original Command:
${item.raw_text}

Intent:
${item.detected_intent}

Created:
${item.created_at || ""}

Generated Output:
${content}
`;

  const blob = new Blob([text], {
    type: "text/plain"
  });

  const url = URL.createObjectURL(blob);

  const a = document.createElement("a");
  a.href = url;
  a.download = getFileName(item);
  a.click();

  URL.revokeObjectURL(url);
}

loadHistory();