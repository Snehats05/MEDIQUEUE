async function handleQueueAction(actionType, appointmentId) {
    // actionType is 'next' (patient arrived) or 'absent' (patient missed)
    const response = await fetch("http://127.0.0.1:5000/admin/action", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ appt_id: appointmentId, action: actionType })
    });
    
    const result = await response.json();
    if (result.status === "success") {
        if(actionType === 'absent') alert("Patient moved back 3 positions.");
        // Reload your admin queue list here
        location.reload(); 
    }
}