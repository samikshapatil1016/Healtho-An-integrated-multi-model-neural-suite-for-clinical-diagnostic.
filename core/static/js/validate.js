function validateNurseForm() {
    let name = document.getElementById("nurseName").value;
    let id = document.getElementById("nurseId").value;

    if (name === "" || id === "") {
        alert("Please fill all required fields.");
        return false;
    }

    alert("Data submitted successfully!");
    return true;
}

function validateDoctorForm() {
    let name = document.getElementById("doctorName").value;
    let id = document.getElementById("doctorId").value;

    if (name === "" || id === "") {
        alert("Please fill all doctor information.");
        return false;
    }

    return true;
}
