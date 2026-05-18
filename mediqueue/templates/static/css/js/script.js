//////////////////////////////////////////////////////////////////////////
// DOCTOR → TIME SLOT DATA
//////////////////////////////////////////////////////////////////////////
const appointmentData = {
    "Cardiology": { 
        "Dr. Amit Sharma": ["10:00 AM - 12:00 PM", "04:00 PM - 06:00 PM"], 
        "Dr. Sneha Kapoor": ["09:00 AM - 11:00 AM", "02:00 PM - 04:00 PM"] 
    },
    "Orthopedics": { 
        "Dr. Neha Varma": ["11:00 AM - 01:00 PM", "03:00 PM - 05:00 PM"] 
    },
    "ENT": { 
        "Dr. Joseph Rao": ["11:00 AM", "12:00 PM", "01:00 PM"] 
    }
};

//////////////////////////////////////////////////////////////////////////
// STEP NAVIGATION
//////////////////////////////////////////////////////////////////////////
function showStep(id) {
    ["step1", "slotSection", "confirmSection"].forEach(s => {
        const el = document.getElementById(s);
        if (el) el.style.display = "none";
    });
    document.getElementById(id).style.display = "block";
}

//////////////////////////////////////////////////////////////////////////
// LOAD SELECTED DOCTOR + TIME SLOTS
//////////////////////////////////////////////////////////////////////////
function verifyAndProceed() {
    const data = JSON.parse(localStorage.getItem("selectedDeptBooking"));
    if (!data) {
        alert("No doctor selected.");
        window.location.href = "departments.html";
        return;
    }

    document.getElementById("displayDept").innerText = data.department;
    document.getElementById("displayDoc").innerText = data.doctor;

    const slotSelect = document.getElementById("slotSelect");
    slotSelect.innerHTML = '<option value="">Select Time</option>';

    appointmentData[data.department][data.doctor].forEach(t => {
        const opt = document.createElement("option");
        opt.value = t;
        opt.textContent = t;
        slotSelect.appendChild(opt);
    });

    showStep("step1");
}

//////////////////////////////////////////////////////////////////////////
// REVIEW APPOINTMENT
//////////////////////////////////////////////////////////////////////////
function reviewBooking() {
    const slot = document.getElementById("slotSelect").value;
    if (!slot) {
        alert("Select a valid slot.");
        return;
    }

    document.getElementById("revDept").innerText =
        document.getElementById("displayDept").innerText;

    document.getElementById("revDoctor").innerText =
        document.getElementById("displayDoc").innerText;

    document.getElementById("revSlot").innerText = slot;

    showStep("confirmSection");
}

//////////////////////////////////////////////////////////////////////////
// QUEUE SYSTEM (Central Storage)
//////////////////////////////////////////////////////////////////////////
function loadQueue() {
    return JSON.parse(localStorage.getItem("doctorQueues")) || {};
}

function saveQueue(data) {
    localStorage.setItem("doctorQueues", JSON.stringify(data));
}

//////////////////////////////////////////////////////////////////////////
// FINAL CONFIRM + TOKEN GENERATION
//////////////////////////////////////////////////////////////////////////
function finalize() {
    const dept = document.getElementById("revDept").innerText;
    const doc = document.getElementById("revDoctor").innerText;
    const slot = document.getElementById("revSlot").innerText;

    let queues = loadQueue();

    if (!queues[doc]) {
        queues[doc] = {
            current: 0,
            list: []
        };
    }

    const token = queues[doc].list.length + 1;

    queues[doc].list.push(token);

    saveQueue(queues);

    const appointment = {
        department: dept,
        doctor: doc,
        time: slot,
        token: token
    };

    localStorage.setItem("activeAppointment", JSON.stringify(appointment));

    window.location.href = "status.html";
}