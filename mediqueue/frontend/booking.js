async function finalizeBooking() {
    const user = JSON.parse(localStorage.getItem("loggedUser"));
    const dept = JSON.parse(localStorage.getItem("selectedDept"));

    const apptData = {
        user_id: user.id,
        doctor_id: dept.docId,
        patient_name: user.name,
        day: dept.selectedDay   // make sure you store selected day
    };

    const res = await fetch("http://127.0.0.1:5000/book", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(apptData)
    });

    const result = await res.json();

    if (result.status === "success") {

        // SAVE FOR STATUS PAGE
        localStorage.setItem("activeAppointment", JSON.stringify({
            id: result.appt_id
        }));

        window.location.href = "status.html";

    }
}function verifyAndProceed() {

    const selection = JSON.parse(localStorage.getItem("selectedDeptBooking"));
    if(!selection){
        alert("No doctor selected. Redirecting...");
        window.location.href="departments.html";
        return;
    }

    const regFormVisible = document.getElementById("registrationForm").classList.contains("active");

    if(regFormVisible){
        const name = document.getElementById("regName").value.trim();
        const age = document.getElementById("regAge").value.trim();
        const phone = document.getElementById("regPhone").value.trim();

        if(!name || !age || !phone){
            alert("Please fill all registration details.");
            return;
        }
    }

    const opVisible = document.getElementById("enterOP").classList.contains("active");

    if(opVisible){
        const op = document.getElementById("opInput").value.trim();
        if(!op){
            alert("Please enter OP number.");
            return;
        }
    }

    document.getElementById("displayDept").innerText = selection.department;
    document.getElementById("displayDoc").innerText = selection.doctor;

    const select = document.getElementById("slotSelect");
    select.innerHTML = '<option value="">Select Time</option>';

    const slots = slotData[selection.department]?.[selection.doctor] || ["09:00 AM","10:00 AM"];
    slots.forEach(s => {
        select.innerHTML += `<option value="${s}">${s}</option>`;
    });

    showStep('slotSection');
}
function finalize() {

    const doctor = document.getElementById("revDoc").innerText;
    const department = document.getElementById("revDept").innerText;
    const slot = document.getElementById("revSlot").innerText;
    const date = document.getElementById("appointmentDate").value;

    if(!date){
        alert("Please select appointment date.");
        showStep("slotSection");
        return;
    }

    const doctorKey = doctor + "_" + date;

    let doctorTokens = JSON.parse(localStorage.getItem("doctorTokens")) || {};

    if(!doctorTokens[doctorKey]) doctorTokens[doctorKey] = 1;

    const token = doctorTokens[doctorKey];

    const appt = {
        name: document.getElementById("regName").value || "Existing Patient",
        age: document.getElementById("regAge").value || "",
        phone: document.getElementById("regPhone").value || "",
        department: department,
        doctor: doctor,
        time: slot,
        date: date,
        token: token
    };

    localStorage.setItem("activeAppointment", JSON.stringify(appt));

    let history = JSON.parse(localStorage.getItem("appointmentHistory")) || [];
    history.push(appt);
    localStorage.setItem("appointmentHistory", JSON.stringify(history));

    doctorTokens[doctorKey] = token + 1;
    localStorage.setItem("doctorTokens", JSON.stringify(doctorTokens));

    window.location.href = "status.html";
}