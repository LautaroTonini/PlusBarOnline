export const passwordHint = 'Usá entre 8 y 128 caracteres, con al menos una letra y un carácter especial, como !, # o @.'

export function isRegistrationPasswordValid(password) {
  const length = [...password].length
  return length >= 8 && length <= 128 && /\p{L}/u.test(password) && /[\p{P}\p{S}]/u.test(password)
}
