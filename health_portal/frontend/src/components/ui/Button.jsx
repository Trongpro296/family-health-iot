const VARIANT_CLASSES = {
  dark: 'btn-dark',
  primary: 'btn-dark',
  outline: 'btn-outline',
  secondary: 'btn-outline',
  danger: 'btn-danger',
  text: 'text-button',
};

export default function Button({
  type = 'button',
  variant = 'dark',
  full = false,
  loading = false,
  loadingLabel,
  disabled = false,
  className = '',
  children,
  ...rest
}) {
  const baseClass = VARIANT_CLASSES[variant] || VARIANT_CLASSES.dark;
  const fullClass = full ? 'full' : '';
  const combined = [baseClass, fullClass, className].filter(Boolean).join(' ');

  return (
    <button
      type={type}
      className={combined}
      disabled={disabled || loading}
      aria-busy={loading || undefined}
      {...rest}
    >
      {loading && loadingLabel ? loadingLabel : children}
    </button>
  );
}
