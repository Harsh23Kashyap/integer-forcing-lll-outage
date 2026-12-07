# UI spec: integer-forcing receivers, exact versus LLL

## Audience and job

A communications or information theory reader who knows MIMO receivers but has not read this paper closely. In under a minute they should learn the question (does choosing the integer matrix with LLL lose 1 percent outage rate against the exact choice), the answer with its denominator (50,000 draws at 20 dB), and where the evidence lives. In a few more minutes they compare receivers on the bench and export a record.

## Visual direction

The research object is an integer lattice: integer-forcing picks integer combinations of the received streams, and the rates sit on a bits per channel use axis. The page reads like an engineering computation pad: pale green ruled paper, dark green ink for the one accent, thin grid lines, figures set in a monospace face. No gradients, no glows, no cards with shadows.

## Type pairing

Futura for headings (weight 500), Charter for running text, Menlo for figures and evidence paths. All are macOS system faces; fallbacks are Avenir Next, Georgia and ui-monospace. Sizes in rem on a 1.25 scale (1, 1.25, 1.563, 1.953) so 200% and 250% text scale cleanly. Tabular figures for every number.

## Palette with contrast

Light: paper #f4f6ee, ink #1d2a20, muted ink #4a5a4e, grid #c9d3c4, accent green ink #003c0f. Dark: paper #121a14, ink #e4ebe2, muted #a9b8ab, grid #3a4a3e, accent #8fd1a2. Every text and line pair is declared in palette.json and checked (text 4.5, ui 3.0).

## Spacing

4px base, steps 4, 8, 12, 16, 24, 32, 48. One measure for prose: 40rem. Sections separated by a ruled hairline and 48px.

## Layout archetype

Computation pad split: the first screen holds the question and the paper's claim on the left column and our measured answer, the control and one action on the right; it stacks to one column on narrow screens. Below: the paper, our study, the bench application, and disclosures.

## Signature visualisation

Rate ruler: one horizontal axis of bits per complex channel use with integer gridlines (the lattice), the five receivers' 1 percent outage rates at 20 dB placed as dots. The two receivers chosen on the bench are drawn in accent ink with labels; the others are hollow muted dots. This is the one measured chart.

## Control states

Buttons and selects: 44px minimum, 1px ink border, paper fill; hover darkens the fill one step; focus is a 3px accent outline with 2px offset; disabled uses muted ink and no pointer. The chosen receiver radio is marked by a filled square, not color alone.

## Motion

One finite, user-started walk along the ruler: Play steps through the five receivers from lowest to highest rate, one per 700 ms, then stops. Pause and hidden tabs stop it. Under reduced motion the Play button is hidden and all five labels show at once.

## Copy tone

Plain, specific, sentence case, no exclamation marks. Every number has its denominator and comes from claims.json. Headings name their own setting (antennas, SNR, draw count).

## References used

1. The paper's own Fig. 7 (outage rate against SNR): informed the choice of the 1 percent outage rate at 20 dB as the single measured quantity and the receiver order on the ruler.
2. Engineering computation pads (green ruled paper): informed the paper and ink palette and the hairline grid.
3. Edward Tufte's dot plots in The Visual Display of Quantitative Information: informed using dots on one axis instead of bars.
4. unslop signs by Damir Sokolovsky (CC BY 4.0): informed the bans on gradients, uppercase tracked labels and equal card rows.
