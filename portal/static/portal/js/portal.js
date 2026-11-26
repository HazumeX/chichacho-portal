/* ChiChaCho Academy Portal — Interactive Modals, Drawers & Master-Detail UI */

function openModal(id) {
  const modal = document.getElementById(id);
  const backdrop = document.getElementById('portalBackdrop');
  if (modal && backdrop) {
    backdrop.classList.add('open');
    modal.classList.add('open');
  }
}

function closeAllOverlays() {
  const backdrop = document.getElementById('portalBackdrop');
  if (backdrop) backdrop.classList.remove('open');
  document.querySelectorAll('.modal-dialog.open, .slide-drawer.open').forEach((el) => {
    el.classList.remove('open');
  });
}

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeAllOverlays();
});

/* ---- Admin: Student Detail Slide-Over Drawer ---- */
async function openStudentDrawer(studentId) {
  const drawer = document.getElementById('studentDrawer');
  const backdrop = document.getElementById('portalBackdrop');
  if (!drawer || !backdrop) return;

  backdrop.classList.add('open');
  drawer.classList.add('open');

  try {
    const res = await fetch(`/admin-portal/api/students/${studentId}/`);
    if (!res.ok) throw new Error('Failed to load student');
    const data = await res.json();

    document.getElementById('sdInitials').textContent = data.initials;
    document.getElementById('sdName').textContent = data.full_name;
    document.getElementById('sdMeta').textContent = `${data.student_id} · Section ${data.section}`;

    const badge = document.getElementById('sdStatusBadge');
    badge.textContent = data.status;
    badge.className = 'badge ' + statusBadgeClass(data.status);

    document.getElementById('sdGpa').textContent = `${data.gpa}%`;
    document.getElementById('sdGpa').className = `drawer-kpi-val ${scoreClass(data.gpa)}`;
    document.getElementById('sdAttendance').textContent = `${data.attendance_rate}%`;
    document.getElementById('sdAttendance').className = `drawer-kpi-val ${scoreClass(data.attendance_rate)}`;
    document.getElementById('sdSubjects').textContent = data.subjects_count;
    document.getElementById('sdAvgScore').textContent = `${data.avg_score}%`;
    document.getElementById('sdAvgScore').className = `drawer-kpi-val ${scoreClass(data.avg_score)}`;

    const statusForm = document.getElementById('sdStatusForm');
    if (statusForm) {
      statusForm.action = `/admin-portal/students/${data.id}/status/`;
      const sel = document.getElementById('sdStatusSelect');
      if (sel) sel.value = data.status;
    }

    const tbody = document.getElementById('sdGradesBody');
    tbody.innerHTML = '';
    if (!data.grades.length) {
      tbody.innerHTML = '<tr><td colspan="4" style="text-align:center;color:#64748b;">No subject grades recorded yet.</td></tr>';
    } else {
      data.grades.forEach((g) => {
        const stClass = g.status === 'Submitted' ? 'badge-submitted' : 'badge-pending';
        tbody.innerHTML += `
          <tr>
            <td style="font-weight:600;color:#1a3a5c;">${escapeHtml(g.subject)}</td>
            <td class="${g.color_class}">${g.score}%</td>
            <td style="font-weight:700;color:#1a3a5c;">${escapeHtml(g.letter_grade)}</td>
            <td><span class="badge ${stClass}">${escapeHtml(g.status)}</span></td>
          </tr>
        `;
      });
    }
  } catch (err) {
    console.error(err);
  }
}

/* ---- Admin: Subject Grade Slide-Over Drawer ---- */
let activeSubjectId = null;

async function openSubjectDrawer(subjectId, section = 'All') {
  activeSubjectId = subjectId;
  const drawer = document.getElementById('subjectDrawer');
  const backdrop = document.getElementById('portalBackdrop');
  if (!drawer || !backdrop) return;

  backdrop.classList.add('open');
  drawer.classList.add('open');

  try {
    const res = await fetch(`/admin-portal/api/subjects/${subjectId}/?section=${encodeURIComponent(section)}`);
    if (!res.ok) throw new Error('Failed to load subject');
    const data = await res.json();

    document.getElementById('subName').textContent = data.name;
    document.getElementById('subMeta').textContent = `${data.teacher} · ${data.sections.join(', ')}`;

    document.getElementById('subAvg').textContent = `${data.class_avg}%`;
    document.getElementById('subAvg').className = `drawer-kpi-val ${scoreClass(data.class_avg)}`;
    document.getElementById('subHighest').textContent = `${data.highest}%`;
    document.getElementById('subLowest').textContent = `${data.lowest}%`;
    document.getElementById('subCount').textContent = data.student_count;

    // Render section pills
    const pillWrap = document.getElementById('subSectionPills');
    const allSections = ['All', ...data.sections];
    pillWrap.innerHTML = allSections
      .map(
        (sec) =>
          `<button type="button" class="filter-pill ${sec === section ? 'active' : ''}" onclick="openSubjectDrawer(${subjectId}, '${escapeHtml(sec)}')">${escapeHtml(sec)}</button>`
      )
      .join('');

    // Render rows
    const tbody = document.getElementById('subRowsBody');
    tbody.innerHTML = '';
    if (!data.rows.length) {
      tbody.innerHTML = '<tr><td colspan="4" style="text-align:center;color:#64748b;padding:24px;">No students found in this section.</td></tr>';
    } else {
      data.rows.forEach((r) => {
        const passBadge = r.passed
          ? '<span class="badge badge-pass">Pass</span>'
          : '<span class="badge badge-fail">Needs Help</span>';
        tbody.innerHTML += `
          <tr>
            <td>
              <div class="student-cell">
                <span class="avatar-circle">${escapeHtml(r.initials)}</span>
                <span style="font-weight:600;color:#1a3a5c;">${escapeHtml(r.student_name)}</span>
              </div>
            </td>
            <td><span class="section-pill">${escapeHtml(r.section)}</span></td>
            <td class="${r.color_class}">${r.score}%</td>
            <td><strong class="${r.color_class}" style="margin-right:6px;">${escapeHtml(r.letter_grade)}</strong> ${passBadge}</td>
          </tr>
        `;
      });
    }
  } catch (err) {
    console.error(err);
  }
}

/* ---- Announcements Interactive Master-Detail ---- */
function selectAnnouncement(cardEl) {
  document.querySelectorAll('.announcement-card').forEach((c) => c.classList.remove('active'));
  cardEl.classList.add('active');

  const id = cardEl.dataset.id;
  const title = cardEl.dataset.title;
  const category = cardEl.dataset.category;
  const urgent = cardEl.dataset.urgent === 'true';
  const date = cardEl.dataset.date;
  const author = cardEl.dataset.author;
  const body = cardEl.dataset.body;

  const empty = document.getElementById('readingEmpty');
  const content = document.getElementById('readingContent');
  if (empty) empty.style.display = 'none';
  if (content) content.style.display = 'block';

  const tagsEl = document.getElementById('rpTags');
  if (tagsEl) {
    let html = `<span class="badge badge-${category.toLowerCase()}">${escapeHtml(category)}</span>`;
    if (urgent) html += ` <span class="badge badge-urgent">Urgent</span>`;
    tagsEl.innerHTML = html;
  }
  document.getElementById('rpTitle').textContent = title;
  document.getElementById('rpMeta').textContent = `Posted on ${date} by ${author}`;
  document.getElementById('rpBody').textContent = body;

  const delForm = document.getElementById('rpDeleteForm');
  if (delForm) {
    delForm.action = `/admin-portal/announcements/${id}/delete/`;
  }
}

/* ---- Helpers ---- */
function statusBadgeClass(status) {
  if (status === 'Active') return 'badge-active';
  if (status === 'Probation') return 'badge-probation';
  return 'badge-at-risk';
}

function scoreClass(score) {
  if (score >= 90) return 'score-green';
  if (score >= 80) return 'score-blue';
  if (score >= 75) return 'score-orange';
  return 'score-red';
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}
