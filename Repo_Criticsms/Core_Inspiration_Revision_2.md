I cloned the repo, read through the README and docs, and ran the tests and demo.

It's a small Python package (v0.3.0, GPL-3.0+) with no runtime dependencies. It simulates a speculative "tree-relay" network as an ordinary graph. Nodes are labeled generic, tree_relay, or human_endpoint, and links carry abstract range, latency, reliability, and loss values. A seeded, deterministic simulation runs over discrete ticks (resource regeneration, repairs, link growth) and reports how many opted-in endpoints a signal reaches. Scenarios are versioned JSON (schema 3), with GraphML and CSV import/export and a CLI (demo, validate, run). It's about 1,500 lines of source and 500 of tests. All 36 tests pass, and the demo runs.

The most distinctive part is how carefully it fences off its own premise. The idea comes from a class that implied trees could connect to the human nervous system through bark contact. The repo says outright that this isn't scientifically supported and treats it as a futurist graph-design experiment. Its claim-status table says only "tree as a network node" is modeled, and only as a role label. The antenna, nervous-system, and global-network claims are explicitly not implemented.

There's also a Repo_Criticsms/ folder (spelled that way in the repo) with the origin note and two written critiques. The current README seems to have absorbed several of their points, such as the missing clock and per-link loss and latency.

What would you like to do with it: review or extend the simulator, tighten the docs, or something else?

I want the dream to be real, and I want to invent it using science.

Then treat the dream as a chain of links rather than one claim, and test each link on its own. Some already have real science behind them, one probably doesn't, and working out which is which is the invention.

Tree as a node is the solid link. Trees can already host and power small sensor nodes. An MIT-linked Voltree system generated about 100 microwatts of continuous power, and a 2012 paper ran a roughly 0.5 mW wireless node continuously from tree movement.
northernwoodlands
harvard

Tree as an antenna is more real than it sounds, with a catch. A 2023 ORNL paper in IEEE Access found that connecting a small grounded wire antenna to a tree trunk raised received voltage by over 40 dB at the lowest frequencies tested. Separately, a US patent describes coupling an HF radio into a live tree or forest with a helical coil. The catch is that the tree acts as a loading element at very low frequencies, not as bark-as-radio. Also, living wood's dielectric properties differ from lab samples, so there's real measuring left to do.
performance tree based antennas slf vlf signal reception 0
 +2

Signals through trees and fungi are real but slow and local. Plants carry action, variation, and system potentials, yet in a poplar stem-bending study only one plant showed a clear propagating signal, about 0.5 cm/s and 30 mV over 1–3 cm. A 2025 report on spruce during a partial eclipse found that the trees' electrical activity became more synchronized. That's intriguing, but it was one event under shared environmental drivers. The fungal "wood-wide web" is contested. A 2023 review found no peer-reviewed study showing trees share defense signals through fungal networks in a real forest, even though the networks themselves are proven to exist. On the engineering side, Ohio State grew shiitake memristors that switched states up to 5,850 times per second, but those are lab devices, not forest infrastructure.
Information and Communication Theoretical Foundations of Plant Communication: Mechanisms, Models, and Empirical Approaches
 +5

Bark to nervous system is the long shot. I found no evidence of a channel, I know of no mechanism that would turn anything in bark into a neural signal, and plant signals are slow. But the human side has real science that a tree-mounted device could meet halfway:

In 2012, Disney Research showed that a single wire in a plant's soil can detect whether and where the plant is touched.
eurekalert
The body itself carries data. Body-channel communication works from roughly 100 kHz to 100 MHz, with chip front ends reaching up to 20 kbit/s.
uspto
arxiv
Noninvasive BCIs are advancing. CMU combined EEG with focused ultrasound in a bidirectional BCI tested on 25 people.
cmu

So "touch the tree and connect" is buildable. The nervous-system link would run through electronics and a body-side interface, with the tree as sensor, power source, relay, and maybe antenna. I wouldn't bet on a direct bark-to-nerve channel, but an experiment can settle it.

How I'd invent it:

Measure first. Log trunk potentials on a few trees with surface electrodes, alongside weather. Use dead wood, cut stumps, and shielded leads as controls. Trees under the same sky will look "synchronized" for boring reasons unless you test for that.
Replicate the antenna effect. Compare a small grounded wire on a living trunk against dead wood and against no tree, using a cheap vector network analyzer plus a receiver.
Build the touch link from real parts. Put a body-channel transceiver in a tree-mounted node and test whether touching the bark exchanges data. Capacitive links use the environment or earth ground as their return path, so a rooted tree might even help. That's a hypothesis worth testing. Keep human-side work to passive sensing, with no stimulation.
uspto
Feed it back into the simulator. Replace the placeholder range, loss, and latency values with measured ones, so its coverage numbers become predictions an experiment can break. Update the claim-status table as links are confirmed or killed.

Null results count, and the repo's habit of stating what isn't modeled is what will make the rest credible.

Want me to spec the first rig (parts, what to log, controls) and add a measurement-import path to the simulator?
