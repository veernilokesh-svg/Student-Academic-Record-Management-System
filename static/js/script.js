document.querySelectorAll("[data-open-modal]").forEach((button) => {
  button.addEventListener("click", () => {
    const dialog = document.getElementById(button.dataset.openModal);
    if (dialog) dialog.showModal();
    if (dialog === document.getElementById("student-modal")) {
      document.getElementById("student-action").value = "add";
      document.getElementById("student-id").readOnly = false;
      document.getElementById("student-modal-title").textContent = "Add Student";
      dialog.querySelector("form").reset();
    }
    if (dialog === document.getElementById("subject-modal")) {
      document.getElementById("subject-action").value = "add";
      document.getElementById("subject-id").readOnly = false;
      document.getElementById("subject-modal-title").textContent = "Add Subject";
      dialog.querySelector("form").reset();
    }
  });
});

document.querySelectorAll("[data-close-modal]").forEach((button) => {
  button.addEventListener("click", () => button.closest("dialog").close());
});

document.querySelectorAll("dialog").forEach((dialog) => {
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog) dialog.close();
  });
});

document.querySelectorAll("[data-confirm]").forEach((button) => {
  button.addEventListener("click", (event) => {
    if (!window.confirm(button.dataset.confirm)) event.preventDefault();
  });
});

document.querySelectorAll("[data-edit]").forEach((button) => {
  button.addEventListener("click", () => {
    const data = JSON.parse(button.dataset.edit);
    document.getElementById("student-action").value = "update";
    document.getElementById("student-id").value = data.student_id;
    document.getElementById("student-id").readOnly = true;
    document.getElementById("student-name").value = data.name;
    document.getElementById("student-course").value = data.course;
    document.getElementById("student-year").value = data.year;
    document.getElementById("student-contact").value = data.contact;
    document.getElementById("student-modal-title").textContent = "Update Student";
    document.getElementById("student-modal").showModal();
  });
});

document.querySelectorAll("[data-edit-subject]").forEach((button) => {
  button.addEventListener("click", () => {
    const data = JSON.parse(button.dataset.editSubject);
    document.getElementById("subject-action").value = "update";
    document.getElementById("subject-id").value = data.subject_id;
    document.getElementById("subject-id").readOnly = true;
    document.getElementById("subject-name").value = data.subject_name;
    document.getElementById("subject-max").value = data.maximum_marks;
    document.getElementById("subject-modal-title").textContent = "Update Subject";
    document.getElementById("subject-modal").showModal();
  });
});

document.querySelectorAll(".toast").forEach((toast) => {
  setTimeout(() => toast.remove(), 3500);
});
