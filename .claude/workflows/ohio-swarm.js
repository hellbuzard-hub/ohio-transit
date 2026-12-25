export const meta = {
  name: 'ohio-swarm',
  description: 'Designs the Ohio Swarm Line: 12 engineers in two waves, 4 agents that try to break it, a fix round and a blind check',
}

// /ohio-swarm {"only": 1} runs wave 1 and stops. Then 2, 3 and 4. This is the safe way on a plan with a usage limit.
// /ohio-swarm runs all four waves in a row. /ohio-swarm {"from": 2} runs wave 2 and everything after it.
const WAVES = [
  { title: 'Design the pieces', agents: ['car-engineer', 'lock-engineer', 'line-engineer', 'power-engineer', 'port-engineer', 'factory-planner'] },
  { title: 'Make them work together', agents: ['swarm-control', 'traffic-engineer', 'money-analyst', 'law-and-permits', 'build-planner', 'inventor'] },
  { title: 'Try to break it', agents: ['break-physics', 'break-safety', 'break-money', 'break-railroad'] },
]
const only = args && args.only
const from = (args && args.from) || 1
const wanted = n => (only ? n === only : n >= from)
const LONG = 20 * 60 * 1000 // some agents run simulations, so give them 20 quiet minutes

const job = name => `You are the ${name} on the Ohio Swarm Line, one of several engineers working at the same time.
Read .claude/agents/${name}.md and do exactly that job. It tells you what else to read.
Write everything in work/${name}/ and finish with work/${name}/report.md.
If work/${name}/ already has files from an earlier try, check them and finish what is missing instead of starting over.
Reply in ten lines or less: what you decided, which numbers changed, and what worries you.`

const lead = (n, title, replies, missing) => `You are the lead engineer of the Ohio Swarm Line. Wave ${n}, "${title}", just ended.
Read CLAUDE.md, spec/numbers.json and every report.md and numbers.json that this wave wrote in work/.
${missing.length ? `These agents gave no answer, so do their most important question yourself: ${missing.join(', ')}.` : ''}
1. Where two agents disagree, run the sums yourself and decide. Write down why.
2. ${n === 3 ? 'For each way the breakers found to break the design: fix the design, or show with a sum why it holds. Redo the part it touches. You may start helpers.' : 'Update spec/numbers.json with the changes you accept. You are the only one who edits it.'}
3. Update spec/numbers.json, run python3 spec/check.py, and note the score. A design result goes in only if its proof is in work/.
4. Add a short entry to work/log.md: what changed, the score, what is still open, what the next wave must know.
If this folder is a git repository, commit.
Reply in ten lines or less, starting with the score.

What the agents said:
${replies.join('\n\n')}`

const notes = []
for (let i = 0; i < WAVES.length; i++) {
  if (!wanted(i + 1)) continue
  const { title, agents } = WAVES[i]
  phase(title)
  const replies = await pipeline(agents, name => agent(job(name), { label: name, stallMs: LONG }))
  const missing = agents.filter((_, k) => !replies[k])
  if (missing.length) log(`No answer from: ${missing.join(', ')}`)
  const said = agents.map((name, k) => `${name}: ${replies[k] || 'no answer'}`)
  notes.push(await agent(lead(i + 1, title, said, missing), { label: `lead, wave ${i + 1}`, stallMs: LONG }))
}

if (!wanted(4)) return notes.filter(Boolean)

phase('Check it blind')
const check = await agent(job('blind-checker'), { label: 'blind-checker', stallMs: LONG })
notes.push(await agent(`You are the lead engineer of the Ohio Swarm Line. A checker recalculated the key numbers without seeing our work.
Read work/blind-checker/report.md. Fix every number that was wrong on our side, run python3 spec/check.py, and add the final entry to work/log.md.
Then reply with: the score, the three strongest reasons this works, the three biggest open problems, and what to build first.

What the checker said:
${check || 'no answer'}`, { label: 'lead, final', stallMs: LONG }))

return notes.filter(Boolean)
