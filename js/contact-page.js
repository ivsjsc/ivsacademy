'use strict';

(function () {
  function message(key) {
    return window.translate(key, document.documentElement.lang.split("-")[0]);
  }

  const RATE_LIMIT_MS = 5000;
  const MIN_TIME_TO_SUBMIT_MS = 2500;
  const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  let lastSubmitAt = 0;

  function getConfig() {
    return window.IVS_CONTACT_CONFIG || {};
  }

  function getEndpoint() {
    const endpoint = String(getConfig().CONTACT_FORM_ENDPOINT || '').trim();
    return endpoint || '';
  }

  function setStatus(formStatus, message, type = 'info') {
    const classes = {
      info: 'mt-4 text-center text-sm text-ivs-text-secondary',
      success: 'mt-4 text-center text-sm text-green-500 font-semibold',
      error: 'mt-4 text-center text-sm text-red-500 font-semibold'
    };
    formStatus.textContent = message;
    formStatus.className = classes[type] || classes.info;
  }

  function validate(values) {
    if (!values.name) return message('enquiry_name');
    if (!values.email) return message('enquiry_email');
    if (!EMAIL_REGEX.test(values.email)) return message('enquiry_format');
    if (!values.phone) return message('enquiry_phone');
    if (!values.message) return message('enquiry_message');
    return '';
  }

  function buildPayload(form) {
    const formData = new FormData(form);
    return Object.fromEntries(formData.entries());
  }

  async function submitToEndpoint(endpoint, payload) {
    const body = new URLSearchParams();
    Object.entries(payload).forEach(([key, value]) => {
      if (value !== undefined && value !== null) body.append(key, String(value));
    });

    const response = await fetch(endpoint, {
      method: 'POST',
      headers: { 
        'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8',
        'Accept': 'application/json'
      },
      body: body.toString()
    });

    const text = await response.text();
    let result = {};
    try {
      result = text ? JSON.parse(text) : {};
    } catch (error) {
      result = {};
    }

    if (!response.ok || result.success === false) {
      throw new Error(result.error || message('enquiry_failed'));
    }

    return result;
  }

  // Only recognized Academy links may set a visible consultation context.
  function initializePartnershipContext(form) {
    const params = new URLSearchParams(window.location.search);
    const paramName = ['interest', 'service', 'topic'].find(name => params.has(name));
    const interest = paramName ? params.get(paramName) : null;
    const topics = new Map([
      ['kindergarten_partnership', 'nav_services_education_kindergarten'],
      ['school_partnership_primary', 'nav_services_education_primary'],
      ['primary_english', 'lkth_collab_lang_title'],
      ['school_partnership_secondary', 'nav_services_education_secondary_high'],
      ['school_partnership_secondary_gallery', 'nav_services_education_secondary_high'],
      ['language_center_partnership', 'nav_services_education_language_centers'],
      ['solutions', 'solutions26_title'],
      ['education', 'education26_title'],
      ['edtech', 'edtech26_title'],
      ['steam_programmes', 'steam26_title'],
      ['language_programmes', 'languages26_title'],
      ['upskill', 'upskill26_title'],
      ['psb_legal', 'psb26_title'],
      ['legal_consulting', 'legal26_title'],
      ['litigation_consulting', 'civil26_title'],
      ['foreign_teacher_quote', 'quote26_intro'],
      ['foreign-teacher-school', 'quote_package_school_title'],
      ['foreign-teacher-center-biz', 'quote_package_center_biz_title'],
      ['foreign-teacher-fulltime', 'quote_package_fulltime_title'],
      ['interior_design', 'edtech26_interior'],
      ['interior_design_final_cta', 'edtech26_interior'],
      ['full-40w', 'it26_consult_full'],
      ['software', 'it26_software'],
      ['hardware', 'it26_hardware'],
      ['network', 'it26_network'],
      ['programming', 'it26_programming'],
      ['robotics', 'it26_robotics']
    ]);
    if (!topics.has(interest)) return;
    const box = document.getElementById('partnership-contact-context');
    const topic = document.getElementById('partnership-contact-topic');
    if (!box || !topic) return;
    const key = topics.get(interest);
    const vietnamese = {
      nav_services_education_kindergarten: 'Liên kết Mầm non',
      nav_services_education_primary: 'Liên kết Tiểu học',
      lkth_collab_lang_title: 'Tiếng Anh Cambridge Super Minds',
      nav_services_education_secondary_high: 'Liên kết THCS & THPT',
      nav_services_education_language_centers: 'Liên kết Trung tâm Ngoại ngữ'
    };
    function updateTopic() {
      const value = message(key);
      topic.textContent = value === key ? (vietnamese[key] || '') : value;
      box.hidden = !topic.textContent;
    }
    updateTopic();
    window.addEventListener('translationsLoaded', updateTopic);
    window.addEventListener('languageChanged', updateTopic);
    // Preserve the established payload schema and user-entered message.
    form.elements.source_page.value = 'contact.html?' + paramName + '=' + interest;
  }

  document.addEventListener('DOMContentLoaded', () => {
    const contactForm = document.getElementById('contact-form');
    const formStatus = document.getElementById('form-status');
    const submitButton = document.getElementById('contact-submit-button');
    const startedAtInput = document.getElementById('contact-started-at');

    if (!contactForm || !formStatus || contactForm.dataset.ivsBound === '1') return;
    contactForm.dataset.ivsBound = '1';
    initializePartnershipContext(contactForm);

    if (startedAtInput && !startedAtInput.value) startedAtInput.value = String(Date.now());

    contactForm.addEventListener('submit', async (event) => {
      event.preventDefault();

      const now = Date.now();
      if (now - lastSubmitAt < RATE_LIMIT_MS) {
        setStatus(formStatus, message('enquiry_fast'), 'error');
        return;
      }

      const payload = buildPayload(contactForm);
      const honeypot = String(payload.botField || '').trim();
      const startedAt = Number(payload.startedAt || 0);
      const elapsedMs = startedAt > 0 ? now - startedAt : 0;
      const validationError = validate(payload);

      if (honeypot) {
        setStatus(formStatus, message('enquiry_invalid'), 'error');
        return;
      }

      if (startedAt > 0 && elapsedMs < MIN_TIME_TO_SUBMIT_MS) {
        setStatus(formStatus, message('enquiry_wait'), 'error');
        return;
      }

      if (validationError) {
        setStatus(formStatus, validationError, 'error');
        return;
      }

      const endpoint = getEndpoint();
      if (!endpoint) {
        console.warn('[Contact] Missing CONTACT_FORM_ENDPOINT. Set it in /js/contact-config.js after deploying the Google Apps Script Web App.');
        setStatus(formStatus, message('enquiry_offline'), 'error');
        return;
      }

      const originalText = submitButton?.textContent || message('enquiry_submit');
      try {
        lastSubmitAt = now;
        if (submitButton) {
          submitButton.disabled = true;
          submitButton.textContent = message('enquiry_sending');
        }
        setStatus(formStatus, message('enquiry_sending'), 'info');

        await submitToEndpoint(endpoint, {
          ...payload,
          source_page: payload.source_page || 'contact.html',
          userAgent: navigator.userAgent
        });

        setStatus(formStatus, message('enquiry_success'), 'success');
        const sourcePage = contactForm.elements.source_page.value;
        contactForm.reset();
        contactForm.elements.source_page.value = sourcePage;
        if (startedAtInput) startedAtInput.value = String(Date.now());
      } catch (error) {
        console.error('[Contact] Submit failed:', error);
        setStatus(formStatus, message('enquiry_retry'), 'error');
      } finally {
        if (submitButton) {
          submitButton.disabled = false;
          submitButton.textContent = originalText;
        }
      }
    });
    // Prevent native POST while deferred scripts are still loading.
    if (submitButton) submitButton.disabled = false;
  });
})();
