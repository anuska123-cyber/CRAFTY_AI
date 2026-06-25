document.addEventListener("DOMContentLoaded", () => {
    // Check if we are on the Workspace Generator page
    const isGeneratorPage = document.getElementById("input-name") !== null;

    if (isGeneratorPage) {
        // --- WORKSPACE GENERATOR LOGIC ---
        const elements = {
            nameInput: document.getElementById("input-name"),
            titleInput: document.getElementById("input-title"),
            orgInput: document.getElementById("input-org"),
            dateInput: document.getElementById("input-date"),
            idInput: document.getElementById("input-id"),
            citationInput: document.getElementById("input-citation"),
            sigInput: document.getElementById("input-signature"),
            themeSelect: document.getElementById("select-theme"),
            
            previewContainer: document.getElementById("cert-preview-frame"),
            previewName: document.getElementById("p-name"),
            previewTitle: document.getElementById("p-title"),
            previewOrg: document.getElementById("p-org"),
            previewDate: document.getElementById("p-date"),
            previewId: document.getElementById("p-id"),
            previewCitation: document.getElementById("p-citation"),
            previewSig: document.getElementById("p-signature")
        };

        if (elements.idInput && !elements.idInput.value) {
            elements.idInput.value = "CRT-" + Math.random().toString(36).substr(2, 6).toUpperCase();
        }

        function updateLivePreview() {
            if (!elements.previewContainer) return;
            elements.previewName.textContent = elements.nameInput.value || "[Recipient Name]";
            elements.previewTitle.textContent = elements.titleInput.value || "[Certificate Title]";
            elements.previewOrg.textContent = elements.orgInput.value || "[Organization Board]";
            elements.previewDate.textContent = elements.dateInput.value || "2026-06-24";
            elements.previewId.textContent = elements.idInput.value || "CRT-XXXXXX";
            elements.previewCitation.textContent = elements.citationInput.value || "[The explicit evaluation citation metric narrative parameters will build out live over this scope location window area.]";
            elements.previewSig.textContent = elements.sigInput.value || "Authorized Authority Signature";

            elements.previewContainer.className = "cert-container shadow-2xl rounded-sm transition-all duration-300";
            elements.previewContainer.classList.add(`theme-${elements.themeSelect.value}`);
        }

        Object.keys(elements).forEach(key => {
            if (elements[key] && (key.endsWith('Input') || key === 'themeSelect')) {
                elements[key].addEventListener("input", updateLivePreview);
                elements[key].addEventListener("change", updateLivePreview);
            }
        });

        updateLivePreview();
    }
});

// --- CITATION UTILITIES FOR GENERATOR PAGE ---
function loadTemplateCitation() {
    const title = document.getElementById("input-title").value || "Outstanding Achievement";
    document.getElementById("input-citation").value = `This certificate is proudly awarded to recognize unmatched distinction, excellence, and mastery showcased throughout the lifecycle duration of ${title}.`;
    document.getElementById("input-citation").dispatchEvent(new Event('input'));
}

async function triggerAICitation() {
    const title = document.getElementById("input-title").value;
    const tone = document.getElementById("select-tone").value;
    
    const response = await fetch('/api/generate-citation', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ award_name: title, tone: tone })
    });
    const data = await response.json();
    document.getElementById("input-citation").value = data.citation;
    document.getElementById("input-citation").dispatchEvent(new Event('input'));
}

// --- AI SMART EXTRACTION PAGE LOGIC ---
async function executeAIExtraction() {
    const textBlock = document.getElementById("raw-extraction-area").value;
    if (!textBlock) return alert("Please enter text for the AI engine to parse.");
    
    try {
        const response = await fetch('/api/extract-text', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: textBlock })
        });
        const data = await response.json();
        
        const generatedCitation = `This certificate explicitly verifies that ${data.name} has successfully fulfilled all technical criteria and program benchmarks for ${data.title}.`;

        // Safely update DOM preview fields on extraction page
        document.getElementById("p-name").textContent = data.name;
        document.getElementById("p-title").textContent = data.title.toUpperCase();
        document.getElementById("p-org").textContent = data.org;
        document.getElementById("p-date").textContent = data.date;
        document.getElementById("p-id").textContent = data.cert_id;
        document.getElementById("p-citation").textContent = generatedCitation;

        // Safely fill out hidden submission form fields
        document.getElementById("form-name").value = data.name;
        document.getElementById("form-title").value = data.title;
        document.getElementById("form-org").value = data.org;
        document.getElementById("form-date").value = data.date;
        document.getElementById("form-id").value = data.cert_id;
        document.getElementById("form-citation").value = generatedCitation;

        // Show components
        document.getElementById("extraction-preview-pane").classList.remove("hidden");
        document.getElementById("hidden-pdf-form").classList.remove("hidden");
        
    } catch (err) {
        console.error("Extraction error:", err);
        alert("Failed to process parsing view updates.");
    }
}

// --- BULK PAGE LOGIC ---
async function submitBulkCsv() {
    const fileInput = document.getElementById("csv-file-picker");
    if(fileInput.files.length === 0) return alert("Please select a valid CSV sheet asset.");
    
    const formData = new FormData();
    formData.append("file", fileInput.files[0]);
    
    const response = await fetch('/api/upload-csv', { method: 'POST', body: formData });
    const result = await response.json();
    
    if(result.success) {
        const wrapper = document.getElementById("bulk-success-render-view");
        wrapper.classList.remove("hidden");
        const list = document.getElementById("bulk-render-list");
        list.innerHTML = "";
        
        result.data.forEach(item => {
            list.innerHTML += `
                <div class="p-3 bg-gray-50 border rounded flex justify-between items-center text-sm">
                    <div><strong>${item.name}</strong> - ${item.title}</div>
                    <div class="text-xs text-gray-400 font-mono">${item.id}</div>
                </div>`;
        });
    } else {
        alert("Execution Error processing file: " + result.error);
    }
}