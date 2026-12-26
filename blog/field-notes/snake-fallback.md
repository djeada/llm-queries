# Who told the snake to turn up?

> **Freshness:** version-sensitive · **Last verified:** 2026-12-26

In the [Snake proxy test](../../projects/snake-llm/test_proxy.js), the
legal moves are `up`, `down` and `right`, in that order. A stand-in for the
model picks `left`. The proxy sends back `{"move":"up"}`. The test passes.

Now imagine you saved every reply the browser received and wanted to count
how often the model chose a legal move. Could you tell that anything went
wrong?

## Send three decisions through the same proxy

Run this from the repository root with Node.js 18 or newer. It uses the
[project’s proxy](../../projects/snake-llm/snake_llm_proxy.js) with a
scripted decision function, so you can see the HTTP responses without
running a model. Only the list of legal moves matters for this test.

```bash
node - <<'JS'
const {createServer} = require('./projects/snake-llm/snake_llm_proxy')
let choice
const server = createServer(async () => {
  if (choice === 'error') throw new Error('simulated model failure')
  return choice
})
server.listen(0, '127.0.0.1', async () => {
  try {
    const url = 'http://127.0.0.1:' + server.address().port + '/snake/decide'
    for (choice of ['up', 'left', 'error']) {
      const response = await fetch(url, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({legalMoves: ['up', 'down', 'right']})
      })
      console.log(choice, response.status, await response.text())
    }
  } finally {
    server.close()
  }
})
JS
```

The first two replies are identical. The proxy accepts `up` and replaces
the illegal `left` with the first legal move, which also happens to be
`up`. Only the thrown error produces a `fallback: true` flag. Counting flags
would catch only one of the two substitutions.

Even a genuine `up` deserves a closer look. The prompt the proxy sends to
a real model asks for the move that puts the snake closest to the food.
In the full test position, going `right` leaves three squares to go. Going
`up` leaves five.

## Follow the move all the way to the board

The [browser controller](../../projects/snake-llm/app.js) picks its own
move on every active LLM tick, even while a request is pending. It favours
shorter distances and penalizes turns. The game advances without waiting.
When the proxy replies, the controller checks the move against the board
as it stands then. A queued turn can still change before `Snake.move()`
uses it.

For a [benchmark](../../skills/llm_evaluation.md), give each request an ID
and record three observations.

- **At the model**, save the raw proposal, legal moves and distances for
  that request. Score legality and the choice of shortest move separately.
- **At the proxy**, log each replacement and its reason, including invalid
  replies that never raise an exception.
- **At the board**, record the tick when the reply arrived, the local
  choice and the direction actually taken. Count ticks with no reply too.

Then replay the same starting positions and food placements with only the
local controller. A high score gets more interesting once you know how
many turns the snake would have made on its own.

---

[All posts](../README.md) · [Test a coding agent](../field-notes/coding-agent-tests.md)
