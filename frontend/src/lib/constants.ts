/** Crops that the backend's yield/fertilizer tables know about (others fall back to generic baselines). */
export const CROPS = [
  { value: 'Wheat', hindi: 'गेहूं', emoji: '🌾' },
  { value: 'Rice', hindi: 'धान', emoji: '🍚' },
  { value: 'Maize', hindi: 'मक्का', emoji: '🌽' },
  { value: 'Cotton', hindi: 'कपास', emoji: '☁️' },
  { value: 'Soybean', hindi: 'सोयाबीन', emoji: '🫘' },
  { value: 'Potato', hindi: 'आलू', emoji: '🥔' },
  { value: 'Tomato', hindi: 'टमाटर', emoji: '🍅' },
  { value: 'Sugarcane', hindi: 'गन्ना', emoji: '🎋' },
] as const;

export const cropEmoji = (name: string) =>
  CROPS.find((c) => c.value.toLowerCase() === name.trim().toLowerCase())?.emoji ?? '🌱';

export const CROP_OPTIONS = CROPS.map((c) => ({ value: c.value, label: `${c.emoji}  ${c.value} · ${c.hindi}` }));

export const SOIL_TYPES = [
  { value: 'Alluvial_Soil', label: 'Alluvial (जलोढ़)' },
  { value: 'Black_Soil', label: 'Black / Regur (काली)' },
  { value: 'Red_Soil', label: 'Red (लाल)' },
  { value: 'Laterite_Soil', label: 'Laterite (लैटेराइट)' },
  { value: 'Clay_Soil', label: 'Clay (चिकनी)' },
  { value: 'Sandy_Soil', label: 'Sandy (बलुई)' },
];

export const SEASONS = [
  { value: 'kharif', label: 'Kharif (खरीफ) · Jun–Oct' },
  { value: 'rabi', label: 'Rabi (रबी) · Nov–Apr' },
  { value: 'zaid', label: 'Zaid (जायद) · Mar–Jun' },
  { value: 'perennial', label: 'Perennial (बारहमासी)' },
];

export const STATES = [
  'Andhra Pradesh', 'Assam', 'Bihar', 'Chhattisgarh', 'Gujarat', 'Haryana', 'Himachal Pradesh',
  'Jharkhand', 'Karnataka', 'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Odisha', 'Punjab',
  'Rajasthan', 'Tamil Nadu', 'Telangana', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal',
];
