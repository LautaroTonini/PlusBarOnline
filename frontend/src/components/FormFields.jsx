export default function FormFields({ fields, defaults = {}, disabled = false }) {
  return <div className="field-grid">
    {fields.map(({ name, label, wide, required = true, ...input }) => (
      <label key={name} className={wide ? 'field field-wide' : 'field'}>
        {label}
        <input name={name} required={required} defaultValue={defaults[name] ?? ''} disabled={disabled} {...input} />
      </label>
    ))}
  </div>
}
