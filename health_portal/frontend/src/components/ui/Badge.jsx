const TONE_CLASSES = {
  neutral: 'pill',
  info: 'pill info',
  warning: 'pill warning',
  error: 'pill error',
  techOk: 'pill tech-ok',
};

export default function Badge({ tone = 'neutral', className = '', children }) {
  const toneClass = TONE_CLASSES[tone] || TONE_CLASSES.neutral;
  const combined = [toneClass, className].filter(Boolean).join(' ');
  return <span className={combined}>{children}</span>;
}
