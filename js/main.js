/**
 * SadaHaq Shaadi Matrimony Replica - Core Interactive Logic
 */

const API_BASE = '/api';

function formatINR(val) {
    if (!val) return 'Not Disclosed';
    return 'Rs. ' + Number(val).toLocaleString('en-IN') + ' LPA';
}

async function searchProfiles(filters = {}) {
    const grid = document.getElementById('candidatesGrid');
    if (!grid) return;

    grid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 40px; color: var(--brown-muted);">Loading verified candidate profiles...</div>';

    try {
        const queryParams = new URLSearchParams();
        for (const [k, v] of Object.entries(filters)) {
            if (v && v !== 'all') queryParams.append(k, v);
        }

        const res = await fetch(API_BASE + '/profiles/search?' + queryParams.toString());
        if (!res.ok) throw new Error('HTTP ' + res.status);
        const data = await res.json();

        if (!data.profiles || data.profiles.length === 0) {
            grid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 40px; background: var(--surface-cream); border: 1px dashed var(--border-warm); border-radius: 8px;"><h4>No matching profiles found</h4><p style="color: var(--brown-muted); margin-top: 6px;">Try adjusting your filters (age range, religion, or district).</p></div>';
            return;
        }

        grid.innerHTML = data.profiles.map(p => `
            <div class="candidate-card">
                <div class="candidate-header">
                    <div class="avatar-circle">${p.full_name ? p.full_name.charAt(0) : 'P'}</div>
                    <div class="candidate-meta">
                        <h4>${p.full_name}</h4>
                        <span class="id-badge">ID: SH-${String(p.id).padStart(5, '0')} | ${p.gender}</span>
                    </div>
                </div>
                <div class="candidate-body">
                    <div class="meta-row">
                        <span class="meta-label">Age / Height:</span>
                        <span class="meta-value">${p.age} Yrs, ${p.height_cm} cm</span>
                    </div>
                    <div class="meta-row">
                        <span class="meta-label">Religion / Caste:</span>
                        <span class="meta-value">${p.religion} (${p.caste || 'Open'})</span>
                    </div>
                    <div class="meta-row">
                        <span class="meta-label">Education:</span>
                        <span class="meta-value">${p.education}</span>
                    </div>
                    <div class="meta-row">
                        <span class="meta-label">Profession:</span>
                        <span class="meta-value">${p.occupation}</span>
                    </div>
                    <div class="meta-row">
                        <span class="meta-label">Location:</span>
                        <span class="meta-value">${p.city}, ${p.state}</span>
                    </div>
                    <div class="meta-row">
                        <span class="meta-label">Annual Income:</span>
                        <span class="meta-value">${formatINR(p.annual_income_lakhs)}</span>
                    </div>
                </div>
                <div class="candidate-footer">
                    <a href="profile-detail.html?id=${p.id}" class="btn btn-outline" style="font-size: 12px; padding: 6px 12px;">View Profile</a>
                    <button onclick="sendConnectRequest(${p.id}, '${p.full_name.replace(/'/g, "\\'")}')" class="btn btn-primary" style="font-size: 12px; padding: 6px 12px;">Connect &#10132;</button>
                </div>
            </div>
        `).join('');

        const countLabel = document.getElementById('resultsCount');
        if (countLabel) {
            countLabel.innerText = `${data.profiles.length} Verified Profiles Found`;
        }
    } catch (err) {
        console.error('Error fetching profiles:', err);
        grid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; padding: 30px; color: var(--terracotta);">Failed to load profiles. Ensure API service is running. (${err.message})</div>`;
    }
}

async function sendConnectRequest(profileId, candidateName) {
    try {
        const res = await fetch(API_BASE + '/interests/send', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                to_profile_id: profileId,
                sender_name: 'Verified Citizen',
                message: 'I came across your matrimonial profile on SadaHaq Shaadi and would like to connect.'
            })
        });

        const result = await res.json();
        if (result.success) {
            showNotification(`Connect interest sent to ${candidateName}!`);
        } else {
            showNotification(`Notice: ${result.message || 'Request recorded'}`);
        }
    } catch (e) {
        showNotification(`Connect request recorded for ${candidateName}`);
    }
}

function showNotification(msg) {
    let banner = document.getElementById('toastBanner');
    if (!banner) {
        banner = document.createElement('div');
        banner.id = 'toastBanner';
        banner.style.position = 'fixed';
        banner.style.bottom = '24px';
        banner.style.right = '24px';
        banner.style.backgroundColor = 'var(--surface-cream)';
        banner.style.border = '2px solid var(--gold)';
        banner.style.padding = '14px 22px';
        banner.style.borderRadius = '8px';
        banner.style.boxShadow = '0 6px 20px rgba(44,24,16,0.15)';
        banner.style.zIndex = '9999';
        banner.style.fontWeight = '700';
        banner.style.color = 'var(--green-dark)';
        document.body.appendChild(banner);
    }
    banner.innerText = msg;
    banner.style.display = 'block';
    setTimeout(() => { banner.style.display = 'none'; }, 4000);
}

function openModal(id) {
    const el = document.getElementById(id);
    if (el) el.style.display = 'flex';
}

function closeModal(id) {
    const el = document.getElementById(id);
    if (el) el.style.display = 'none';
}

document.addEventListener('DOMContentLoaded', () => {
    const quickForm = document.getElementById('quickSearchForm');
    if (quickForm) {
        quickForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const gender = document.getElementById('searchGender')?.value;
            const religion = document.getElementById('searchReligion')?.value;
            const city = document.getElementById('searchCity')?.value;
            searchProfiles({ gender, religion, city });
        });
    }

    const filterForm = document.getElementById('advancedFilterForm');
    if (filterForm) {
        filterForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const formData = new FormData(filterForm);
            const filters = Object.fromEntries(formData.entries());
            searchProfiles(filters);
        });
    }

    if (document.getElementById('candidatesGrid')) {
        searchProfiles({});
    }
});
