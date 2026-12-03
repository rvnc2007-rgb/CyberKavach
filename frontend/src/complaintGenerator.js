// src/complaintGenerator.js

/**
 * Generates a ready-to-file National Cybercrime Reporting Portal (cybercrime.gov.in)
 * and 1930 Helpline complaint draft from either a Scam Checker Verdict or a Citizen Report.
 */
export function build1930ReportFromVerdict(inputText = '', result = {}) {
  const now = new Date();
  const timestamp = now.toLocaleString('en-IN', {
    dateStyle: 'medium',
    timeStyle: 'short'
  });

  const indicators = (result.detected_indicators || []).join(', ') || 'None listed';
  const upiBlock = result.upi_qr
    ? `\n- Decoded UPI ID (VPA): ${result.upi_qr.upi_id || 'N/A'}\n- Payee Display Name: ${result.upi_qr.payee_name || 'N/A'}\n- Pre-filled QR Amount: ${result.upi_qr.amount ? 'Rs. ' + result.upi_qr.amount : 'Not set'}`
    : '';

  return [
    '============================================================',
    'CYBER FRAUD INCIDENT SUMMARY (FOR 1930 / CYBERCRIME.GOV.IN)',
    '============================================================',
    `Generated On          : ${timestamp}`,
    `CyberKavach Risk Score: ${result.score ?? 'N/A'}% (${result.status || 'UNKNOWN'} / ${result.prediction || 'N/A'})`,
    `Detected Language     : ${result.detected_language || 'N/A'}`,
    `Detected Fraud Signals: ${indicators}`,
    '',
    '1. SUSPICIOUS MESSAGE / NUMBER / LINK:',
    inputText || result.extracted_media_text || '[Uploaded Screenshot / Audio]',
    upiBlock ? `\n2. DECODED UPI QR DETAILS:${upiBlock}` : '',
    '',
    '3. VICTIM & TRANSACTION DETAILS (FILL BEFORE CALLING 1930):',
    '- Victim Full Name          : [Enter Your Name]',
    '- Bank-Registered Mobile No : [Enter 10-Digit Mobile]',
    '- Bank / Wallet Name        : [e.g., SBI / HDFC / PhonePe / GPay]',
    '- Date & Time of Debit      : [DD/MM/YYYY, HH:MM]',
    '- Amount Lost (in Rs.)      : [Enter Amount or 0 if avoided]',
    '- 12-Digit UTR / RRN No.    : [Copy from Bank SMS / UPI History]',
    '- Fraudster Phone / UPI ID  : [Enter Suspect Number / VPA / Link]',
    '',
    '4. OFFICIAL ACTION CHECKLIST:',
    '   [ ] Call 1930 immediately (toll-free, 24x7) if money was debited.',
    '   [ ] File full written complaint on https://cybercrime.gov.in using your 1930 acknowledgement ID.',
    '   [ ] Notify your bank in writing on the same day and attach uncropped screenshots.',
    '============================================================'
  ]
    .filter((line) => line !== undefined)
    .join('\n');
}

export function build1930ReportFromComplaint(complaint = {}) {
  return [
    '============================================================',
    'CYBER FRAUD INCIDENT SUMMARY (FOR 1930 / CYBERCRIME.GOV.IN)',
    '============================================================',
    `Incident Date         : ${complaint.dateISO || 'N/A'}`,
    `Reported By           : ${complaint.reporterName || 'Anonymous Citizen'}`,
    `Scam Category         : ${complaint.category || 'Cyber Fraud'}`,
    `Suspect Phone / ID    : ${complaint.scammerNumber || 'Not provided'}`,
    `Amount Lost (Rs.)     : Rs. ${Number(complaint.amountLost || 0).toLocaleString('en-IN')}`,
    '',
    'INCIDENT HEADLINE:',
    complaint.title || '',
    '',
    'DETAILED DESCRIPTION:',
    complaint.description || '',
    '',
    'ADDITIONAL DETAILS TO KEEP READY FOR 1930 / CYBERCRIME.GOV.IN:',
    '- 12-Digit UTR / RRN Reference : [Copy from Bank SMS / UPI App]',
    '- Your Bank / Wallet Name      : [Enter Bank Name]',
    '- Evidence Attached            : [Attach uncropped chat, call log & SMS screenshots]',
    '============================================================'
  ].join('\n');
}

export async function copyReportText(reportText) {
  try {
    await navigator.clipboard.writeText(reportText);
    return true;
  } catch {
    const ta = document.createElement('textarea');
    ta.value = reportText;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand('copy');
    document.body.removeChild(ta);
    return ok;
  }
}

export function downloadReportText(reportText, filename = 'CyberKavach_1930_Report.txt') {
  const blob = new Blob([reportText], { type: 'text/plain;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}