// src/contentModeration.js

const ABUSE_REGEX =
  /\b(fuck(?:ing|ed|er|off)?|shit(?:ty)?|bitch(?:es)?|bastard|asshole|motherfucker|dickhead|cunt|slut|whore|porn|nude|nudes|xxx|sexting|madarchod|behenchod|bhenchod|bhosdike|chutiya|gandu|harami|kamina|randi|lodu|lanja|dengu|puku|modda|bokachoda|khanki|magi|zavadya)\b|(मादरचोद|बहनचोद|चूतिया|गांडू|रंडी|भोसड़ीके|లంజ|దెంగు|বোকাচোদা|মাগী)/i;

const ALLOWED_IMAGE_TYPES = ['image/png', 'image/jpeg', 'image/webp'];

/**
 * Checks citizen-submitted text fields for vulgarity, slurs, or sexually explicit words.
 * Returns { allowed: boolean, reason?: string }
 */
export function moderateCitizenText(...fields) {
  const combined = fields.filter(Boolean).join(' ');
  if (ABUSE_REGEX.test(combined)) {
    return {
      allowed: false,
      reason:
        'Please remove abusive, vulgar, or explicit words before publishing. Describe the scam factually so everyone—including families and seniors—can read it safely.'
    };
  }
  return { allowed: true };
}

/**
 * Validates uploaded proof screenshots (MIME type, size, and basic image integrity/explicit heuristic).
 * Returns Promise<{ allowed: boolean, reason?: string }>
 */
export function validateProofImage(file) {
  return new Promise((resolve) => {
    if (!file) {
      resolve({ allowed: true });
      return;
    }

    if (!ALLOWED_IMAGE_TYPES.includes(file.type)) {
      resolve({
        allowed: false,
        reason: 'Only PNG, JPG, or WEBP screenshot images are allowed.'
      });
      return;
    }

    if (file.size > 4 * 1024 * 1024) {
      resolve({
        allowed: false,
        reason: 'Please upload a screenshot smaller than 4 MB.'
      });
      return;
    }

    // Verify the file is a genuine decodable image and check extreme skin-tone proportion heuristic
    const img = new Image();
    const objUrl = URL.createObjectURL(file);

    img.onload = () => {
      try {
        const canvas = document.createElement('canvas');
        const w = 64;
        const h = 64;
        canvas.width = w;
        canvas.height = h;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(img, 0, 0, w, h);
        const { data } = ctx.getImageData(0, 0, w, h);

        let skinPixels = 0;
        const total = w * h;
        for (let i = 0; i < data.length; i += 4) {
          const r = data[i];
          const g = data[i + 1];
          const b = data[i + 2];
          // Standard RGB skin-cluster heuristic (used only at high threshold so normal chats pass)
          if (
            r > 95 &&
            g > 40 &&
            b > 20 &&
            Math.max(r, g, b) - Math.min(r, g, b) > 15 &&
            Math.abs(r - g) > 15 &&
            r > g &&
            r > b
          ) {
            skinPixels++;
          }
        }

        const skinRatio = skinPixels / total;
        URL.revokeObjectURL(objUrl);

        if (skinRatio > 0.65) {
          resolve({
            allowed: false,
            reason:
              'This image was flagged by our visual safety filter. Please upload only clear SMS, call log, or payment transaction screenshots (no personal or explicit photos).'
          });
          return;
        }

        resolve({ allowed: true });
      } catch {
        URL.revokeObjectURL(objUrl);
        resolve({ allowed: true });
      }
    };

    img.onerror = () => {
      URL.revokeObjectURL(objUrl);
      resolve({
        allowed: false,
        reason: 'Invalid or corrupted image file. Please upload a valid screenshot.'
      });
    };

    img.src = objUrl;
  });
}