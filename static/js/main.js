// ─────────────────────────────────────────────
// AGROTRADE — Main JavaScript
// ─────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', function () {

    // ── LAND MAP ──────────────────────────────────
    const mapEl = document.getElementById('land-map');
    if (mapEl) {
        const landDataEl = document.getElementById('land-map-data');
        let listings = [];

        if (landDataEl) {
            try {
                listings = JSON.parse(landDataEl.textContent || '[]');
            } catch (e) {
                listings = [];
            }
        }

        // Center on Kenya
        const map = L.map('land-map').setView([-0.023559, 37.906193], 6);

        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors',
            maxZoom: 18,
        }).addTo(map);

        // Custom marker icon
        const greenIcon = L.divIcon({
            className: 'custom-map-marker',
            html: '<div style="background:#2d7a52;color:white;border-radius:50% 50% 50% 0;width:32px;height:32px;transform:rotate(-45deg);border:3px solid white;box-shadow:0 2px 8px rgba(0,0,0,0.3);display:flex;align-items:center;justify-content:center;"><span style="transform:rotate(45deg);font-size:14px;">🏡</span></div>',
            iconSize: [32, 32],
            iconAnchor: [16, 32],
            popupAnchor: [0, -36],
        });

        if (listings.length > 0) {
            listings.forEach(function (item) {
                if (item.latitude && item.longitude) {
                    const typeLabel = item.listing_type === 'sale' ? 'For Sale' :
                                      item.listing_type === 'lease' ? 'For Lease' : 'Sale/Lease';
                    const popup = `
                        <div style="font-family:'DM Sans',sans-serif;min-width:180px;">
                            <strong style="font-size:14px;color:#1a3a2a;">${item.title}</strong>
                            <div style="color:#6b7280;font-size:12px;margin:4px 0;">
                                📍 ${item.county} &nbsp;|&nbsp; ${item.size_acres} acres
                            </div>
                            <div style="color:#2d7a52;font-weight:700;font-size:14px;margin:4px 0;">
                                KES ${parseInt(item.price).toLocaleString()}
                            </div>
                            <span style="background:${item.listing_type === 'sale' ? '#2d7a52' : '#f59e0b'};
                                         color:white;padding:2px 8px;border-radius:100px;font-size:11px;font-weight:700;">
                                ${typeLabel}
                            </span>
                            <div style="margin-top:10px;">
                                <a href="/land/${item.slug}/"
                                   style="background:#2d7a52;color:white;padding:6px 14px;border-radius:6px;
                                          font-size:13px;font-weight:600;text-decoration:none;display:inline-block;">
                                    View Details →
                                </a>
                            </div>
                        </div>
                    `;
                    L.marker([parseFloat(item.latitude), parseFloat(item.longitude)], { icon: greenIcon })
                        .addTo(map)
                        .bindPopup(popup);
                }
            });
        } else {
            // Default Kenya markers when no data
            const mapMsg = document.createElement('div');
            mapMsg.style.cssText = 'text-align:center;padding:20px;color:#6b7280;';
            mapMsg.textContent = 'Add land listings with coordinates to see them on the map.';
        }
    }

    // ── COPY FARM URL ──────────────────────────────
    const copyBtns = document.querySelectorAll('.copy-url-btn');
    copyBtns.forEach(function (btn) {
        btn.addEventListener('click', function () {
            const url = btn.getAttribute('data-url') || window.location.href;
            navigator.clipboard.writeText(url).then(function () {
                const original = btn.innerHTML;
                btn.innerHTML = '<i class="bi bi-check-circle-fill me-1"></i>Copied!';
                btn.style.background = '#2d7a52';
                setTimeout(function () {
                    btn.innerHTML = original;
                    btn.style.background = '';
                }, 2500);
            }).catch(function () {
                // Fallback
                const textarea = document.createElement('textarea');
                textarea.value = url;
                document.body.appendChild(textarea);
                textarea.select();
                document.execCommand('copy');
                document.body.removeChild(textarea);
                btn.innerHTML = '<i class="bi bi-check-circle-fill me-1"></i>Copied!';
                setTimeout(function () {
                    btn.innerHTML = '<i class="bi bi-clipboard me-1"></i>Copy Link';
                }, 2500);
            });
        });
    });

    // ── SHARE ON WHATSAPP ──────────────────────────
    const whatsappShareBtns = document.querySelectorAll('.whatsapp-share-btn');
    whatsappShareBtns.forEach(function (btn) {
        btn.addEventListener('click', function () {
            const text = btn.getAttribute('data-text') || document.title;
            const url = btn.getAttribute('data-url') || window.location.href;
            const waUrl = `https://wa.me/?text=${encodeURIComponent(text + '\n' + url)}`;
            window.open(waUrl, '_blank');
        });
    });

    // ── IMAGE PREVIEW ON LISTING FORM ─────────────
    const imageInputs = document.querySelectorAll('input[type="file"][accept="image/*"]');
    imageInputs.forEach(function (input) {
        input.addEventListener('change', function () {
            const previewId = input.id + '-preview';
            let preview = document.getElementById(previewId);

            if (!preview) {
                preview = document.createElement('div');
                preview.id = previewId;
                preview.style.cssText = 'margin-top:8px;';
                input.parentNode.insertBefore(preview, input.nextSibling);
            }

            preview.innerHTML = '';

            if (input.files && input.files[0]) {
                const reader = new FileReader();
                reader.onload = function (e) {
                    const img = document.createElement('img');
                    img.src = e.target.result;
                    img.style.cssText = 'width:100px;height:80px;object-fit:cover;border-radius:8px;border:2px solid #b8e8cd;';
                    preview.appendChild(img);
                    const label = document.createElement('span');
                    label.style.cssText = 'font-size:12px;color:#38976a;font-weight:600;margin-left:8px;';
                    label.textContent = '✓ Photo selected';
                    preview.appendChild(label);
                };
                reader.readAsDataURL(input.files[0]);
            }
        });
    });

    // ── FILTER FORM AUTO-SUBMIT ────────────────────
    const filterSelects = document.querySelectorAll('.filter-auto-submit');
    filterSelects.forEach(function (select) {
        select.addEventListener('change', function () {
            const form = select.closest('form');
            if (form) form.submit();
        });
    });

    // ── PRICE RANGE DISPLAY ────────────────────────
    const priceRangeInputs = document.querySelectorAll('input[type="range"].price-range');
    priceRangeInputs.forEach(function (input) {
        const displayEl = document.getElementById(input.id + '-display');
        if (displayEl) {
            input.addEventListener('input', function () {
                displayEl.textContent = 'KES ' + parseInt(input.value).toLocaleString();
            });
        }
    });

    // ── SMOOTH SCROLL FOR ANCHOR LINKS ────────────
    document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
        anchor.addEventListener('click', function (e) {
            const target = document.querySelector(anchor.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });

    // ── LISTING CARD HOVER EFFECT ──────────────────
    const listingCards = document.querySelectorAll('.listing-card, .land-card');
    listingCards.forEach(function (card) {
        card.addEventListener('mouseenter', function () {
            card.style.zIndex = '2';
        });
        card.addEventListener('mouseleave', function () {
            card.style.zIndex = '';
        });
    });

    // ── NAVBAR SCROLL EFFECT ───────────────────────
    const navbar = document.querySelector('.navbar-agro');
    if (navbar) {
        window.addEventListener('scroll', function () {
            if (window.scrollY > 50) {
                navbar.style.boxShadow = '0 4px 24px rgba(30,77,53,0.15)';
            } else {
                navbar.style.boxShadow = '0 2px 16px rgba(30, 77, 53, 0.08)';
            }
        });
    }

    // ── MULTI-IMAGE GALLERY VIEWER ─────────────────
    const mainImg = document.getElementById('main-product-image');
    const thumbImgs = document.querySelectorAll('.product-thumb');
    if (mainImg && thumbImgs.length > 0) {
        thumbImgs.forEach(function (thumb) {
            thumb.addEventListener('click', function () {
                mainImg.src = thumb.src;
                thumbImgs.forEach(t => t.classList.remove('active-thumb'));
                thumb.classList.add('active-thumb');
            });
        });
    }

    // ── PHONE NUMBER FORMATTER ─────────────────────
    const phoneInputs = document.querySelectorAll('input[name="phone"], input[name="whatsapp"]');
    phoneInputs.forEach(function (input) {
        input.addEventListener('blur', function () {
            let val = input.value.replace(/\s+/g, '').replace(/-/g, '');
            if (val.startsWith('07') || val.startsWith('01')) {
                val = '254' + val.substring(1);
            } else if (val.startsWith('+254')) {
                val = val.substring(1);
            }
            input.value = val;
        });
    });

});
