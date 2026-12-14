import assert from 'node:assert/strict'
import test from 'node:test'
import { isRegistrationPasswordValid } from '../src/auth/registrationPassword.js'

test('acepta ocho caracteres o más con una letra y un signo o símbolo', () => {
  assert.equal(isRegistrationPasswordValid('Ábcd123!'), true)
  assert.equal(isRegistrationPasswordValid('Áb12345€'), true)
  assert.equal(isRegistrationPasswordValid('a!'.repeat(64)), true)
})

test('rechaza una longitud inválida o una clase de caracteres faltante', () => {
  for (const password of ['abc123!', 'abc12345', 'abc1234 ', '1234567!', `${'a'.repeat(128)}!`]) {
    assert.equal(isRegistrationPasswordValid(password), false)
  }
})
