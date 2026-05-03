function setProgress(barId, textId, percent, text) {
    const bar = document.getElementById(barId);
    const label = document.getElementById(textId);

    if (bar) {
        bar.style.width = `${Math.max(0, Math.min(100, percent))}%`;
    }

    if (label) {
        label.textContent = text;
    }
}

function wireUploadProgress() {
    const form = document.getElementById("uploadForm");

    if (!form) {
        return;
    }

    form.addEventListener("submit", (event) => {
        event.preventDefault();

        const formData = new FormData(form);
        const request = new XMLHttpRequest();

        setProgress("uploadProgressBar", "uploadProgressText", 0, "Starting");

        request.upload.addEventListener("progress", (progressEvent) => {
            if (!progressEvent.lengthComputable) {
                setProgress("uploadProgressBar", "uploadProgressText", 20, "Uploading");
                return;
            }

            const percent = Math.round((progressEvent.loaded / progressEvent.total) * 100);
            setProgress("uploadProgressBar", "uploadProgressText", percent, `${percent}%`);
        });

        request.addEventListener("load", () => {
            if (request.status >= 200 && request.status < 400) {
                setProgress("uploadProgressBar", "uploadProgressText", 100, "Complete");
                window.location.href = "/";
                return;
            }

            setProgress("uploadProgressBar", "uploadProgressText", 0, "Failed");
        });

        request.addEventListener("error", () => {
            setProgress("uploadProgressBar", "uploadProgressText", 0, "Failed");
        });

        request.open("POST", form.action);
        request.send(formData);
    });
}

async function downloadWithProgress(link) {
    const response = await fetch(link.href, {
        credentials: "same-origin"
    });

    if (!response.ok || !response.body) {
        throw new Error("Download failed");
    }

    const total = Number(response.headers.get("content-length")) || 0;
    const reader = response.body.getReader();
    const chunks = [];
    let received = 0;

    setProgress("downloadProgressBar", "downloadProgressText", 0, "Starting");

    while (true) {
        const { done, value } = await reader.read();

        if (done) {
            break;
        }

        chunks.push(value);
        received += value.length;

        if (total) {
            const percent = Math.round((received / total) * 100);
            setProgress("downloadProgressBar", "downloadProgressText", percent, `${percent}%`);
        } else {
            setProgress("downloadProgressBar", "downloadProgressText", 35, "Receiving");
        }
    }

    const blob = new Blob(chunks);
    const url = URL.createObjectURL(blob);
    const temporaryLink = document.createElement("a");

    temporaryLink.href = url;
    temporaryLink.download = link.dataset.filename || "download";
    document.body.appendChild(temporaryLink);
    temporaryLink.click();
    temporaryLink.remove();

    URL.revokeObjectURL(url);
    setProgress("downloadProgressBar", "downloadProgressText", 100, "Complete");
}

function wireDownloadProgress() {
    document.querySelectorAll(".download-link").forEach((link) => {
        link.addEventListener("click", async (event) => {
            event.preventDefault();

            try {
                await downloadWithProgress(link);
            } catch (error) {
                setProgress("downloadProgressBar", "downloadProgressText", 0, "Failed");
                window.location.href = link.href;
            }
        });
    });
}

wireUploadProgress();
wireDownloadProgress();
