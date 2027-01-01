const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const { Sequelize, QueryTypes } = require('/juice-shop/node_modules/sequelize')

const root = '/remediation'
const loginSource = fs.readFileSync(`${root}/routes/login.ts`, 'utf8')
const searchSource = fs.readFileSync(`${root}/routes/search.ts`, 'utf8')
const redirectSource = fs.readFileSync(`${root}/lib/insecurity.ts`, 'utf8')
const loginSql = loginSource.match(/models\.sequelize\.query\('([^']+)', \{/)[1]
const searchSql = searchSource.match(/models\.sequelize\.query\("([^"]+)", \{/)[1]
assert(loginSource.includes('replacements: { email:'))
assert(searchSource.includes('replacements: { term }'))

async function main () {
  const db = new Sequelize({ dialect: 'sqlite', storage: ':memory:', logging: false })
  await db.query('CREATE TABLE Users (id INTEGER, email TEXT, password TEXT, deletedAt TEXT)')
  await db.query('CREATE TABLE Products (id INTEGER, name TEXT, description TEXT, deletedAt TEXT)')
  await db.query('INSERT INTO Users VALUES (1, :email, :password, NULL)', { replacements: { email: 'synthetic@example.invalid', password: 'hash-value' } })
  await db.query('INSERT INTO Products VALUES (1, :name, :description, NULL)', { replacements: { name: 'Apple Juice', description: 'A drink' } })
  await db.query('INSERT INTO Products VALUES (2, :name, :description, :deletedAt)', { replacements: { name: 'Hidden Product', description: 'Private', deletedAt: '2027-01-01' } })

  const valid = await db.query(loginSql, { replacements: { email: 'synthetic@example.invalid', password: 'hash-value' }, type: QueryTypes.SELECT })
  const invalid = await db.query(loginSql, { replacements: { email: "' or 1=1--", password: 'hash-value' }, type: QueryTypes.SELECT })
  assert.equal(valid.length, 1)
  assert.equal(invalid.length, 0)

  const search = async (input) => {
    const criteria = input.substring(0, 200).replace(/[!%_]/g, (character) => `!${character}`)
    return db.query(searchSql, { replacements: { term: `%${criteria}%` }, type: QueryTypes.SELECT })
  }
  assert.equal((await search('Apple')).length, 1)
  assert.equal((await search("')) union select * from users--")).length, 0)
  assert.equal((await search('%__secureloop_no_match__%')).length, 0)
  assert.equal((await search('Hidden Product')).length, 0)

  const block = redirectSource.slice(redirectSource.indexOf('export const redirectAllowlist'), redirectSource.indexOf('export const roles'))
    .replace(/export const/g, 'const')
    .replace('(url: string)', '(url)')
  const isRedirectAllowed = vm.runInNewContext(`${block}\nisRedirectAllowed`, { URL })
  assert.equal(isRedirectAllowed('https://github.com/juice-shop/juice-shop'), true)
  assert.equal(isRedirectAllowed('https://github.com/juice-shop/juice-shop/issues'), true)
  assert.equal(isRedirectAllowed('https://example.invalid/?next=https://github.com/juice-shop/juice-shop'), false)
  assert.equal(isRedirectAllowed('https://github.com.evil.invalid/juice-shop/juice-shop'), false)
  assert.equal(isRedirectAllowed('javascript:alert(1)'), false)
  assert.equal(isRedirectAllowed(undefined), false)
  await db.close()
  console.log('Juice Shop isolated SQL and redirect checks passed')
}

main().catch((error) => { console.error(error); process.exitCode = 1 })
