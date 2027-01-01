declare const models: any
declare const req: any

function vulnerableLogin() {
  // ruleid: secureloop.sequelize-interpolated-sql
  models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email}'`)
}

function vulnerableSearch() {
  // ruleid: secureloop.sequelize-interpolated-sql
  models.sequelize.query(`SELECT * FROM Products WHERE name LIKE '%${req.query.q}%'`)
}

function safeLogin() {
  // ok: secureloop.sequelize-interpolated-sql
  models.sequelize.query('SELECT * FROM Users WHERE email = :email', { replacements: { email: req.body.email } })
}

function safeSearch() {
  const term = `%${req.query.q}%`
  // ok: secureloop.sequelize-interpolated-sql
  models.sequelize.query('SELECT * FROM Products WHERE name LIKE :term', { replacements: { term } })
}
