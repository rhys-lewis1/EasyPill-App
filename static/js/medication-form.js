function toggleFrequencyFields() {
    const selected = document.querySelector('input[name="frequency"]:checked')?.value;
    document.getElementById('specific-days').style.display = 'none';
    document.getElementById('x-days').style.display = 'none';

    if (selected === 'specific_days') {
    document.getElementById('specific-days').style.display = 'flex';
    } else if (selected === 'x_days') {
    document.getElementById('x-days').style.display = 'block';
    }
}

function generateDoseFields() {
    const doseCount = parseInt(document.getElementById('doses_per_day').value);
    const container = document.getElementById('dose-fields');
    container.innerHTML = '';

        for (let i = 0; i < doseCount; i++) {
            container.innerHTML += `
            <div class="dose-row">
                <div class="dose-row-number">${i + 1}.</div>
                <input type="time" name="time_${i}" required>
                <input type="number" name="dose_${i}" placeholder="Dosage" min="1" max="10" value="1" onkeyup=enforceMinMax(this) required>
            </div>
            `;
        }
    }

function enforceMinMax(el) {
    if (el.value != "") {
        if (parseInt(el.value) < parseInt(el.min)) {
        el.value = el.min;
        }
        if (parseInt(el.value) > parseInt(el.max)) {
        el.value = el.max;
        }
    }
}

window.onload = function () {
    toggleFrequencyFields();
    const isEditing = document.form.dataset.editing === "true";
    if (!isEditing) {
        generateDoseFields(); 
    }
}