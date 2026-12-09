const inrFormatter = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  maximumFractionDigits: 0,
});

const numFormatter = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 1 });

export const inr = (value: number | null | undefined) =>
  value === null || value === undefined || Number.isNaN(value) ? '—' : inrFormatter.format(value);

export const num = (value: number | null | undefined, digits = 1) =>
  value === null || value === undefined || Number.isNaN(value)
    ? '—'
    : digits === 1
      ? numFormatter.format(value)
      : value.toLocaleString('en-IN', { maximumFractionDigits: digits });

export const pct = (value: number, digits = 0) => `${(value * 100).toFixed(digits)}%`;

/** Turn PlantVillage-style labels like `Tomato___Late_blight` into `Tomato · Late blight`. */
export const prettyClass = (label: string) =>
  label
    .replace(/_{3}/g, ' · ')
    .replace(/_{2}/g, ' · ')
    .replace(/_/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();

export const shortDate = (iso: string) => {
  const d = new Date(iso.length === 10 ? `${iso}T00:00:00` : iso);
  return Number.isNaN(d.getTime())
    ? iso
    : d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
};

export const greeting = () => {
  const h = new Date().getHours();
  if (h < 12) return { en: 'Good morning', hi: 'सुप्रभात' };
  if (h < 17) return { en: 'Good afternoon', hi: 'नमस्ते' };
  return { en: 'Good evening', hi: 'शुभ संध्या' };
};
