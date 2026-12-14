export const personalFields = [
  { name: 'first_name', label: 'Nombre', autoComplete: 'given-name', maxLength: 100 },
  { name: 'last_name', label: 'Apellido', autoComplete: 'family-name', maxLength: 100 },
  { name: 'email', label: 'Correo electrónico', type: 'email', autoComplete: 'email', maxLength: 254, wide: true },
  { name: 'birth_date', label: 'Fecha de nacimiento', type: 'date', autoComplete: 'bday', min: '1000-01-01' },
]
