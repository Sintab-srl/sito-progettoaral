---
title: "Composizione di relazioni"
date: "2020-11-15 22:45:32 +0100"
categories: ["Relazioni"]
ref: glossario-composizione-di-relazioni
---
Assegnate due [relazioni](/2015/04/21/relaione/)

*R*: A → B  e  *S*: C → D

quando l’insieme B di arrivo della relazione *R* è incluso nell’insieme C di partenza della relazione *S*, si può costruire una nuova relazione da A verso D che contiene le coppie (a, d) tali che (a, b) ∈ *R* e (b, d) ∈ *S*.

Questa relazione si chiama **relazione composta** di *R* ed *S* e si indica con ***S* ∘ *R***.

Alcuni esempi servono bene a chiarire il concetto.

a) Siano A un insieme di persone, B l’insieme delle province italiane, C l’insieme delle regioni italiane. Consideriamo le seguenti relazioni:

- *R*: A → B, “a è nato nella provincia b”
- *S*: B → C, “b è una provincia della regione c”

Le due relazioni *R* ed *S* collegano in modo “naturale” gli elementi di A e C e precisamente possiamo dire che la persona a è in relazione con la regione c se è nata in una delle province della regione c. La relazione composta *S* ∘ *R*: A → C è “… è nato nella regione …”.

b) Siano date le funzioni:

- f: ℕ → ℕ tale che f(n) = n + 1
- g: ℕ → ℕ tale che g(n) = n · 4

La funzione composta g ∘ f è quella che ad ogni numero naturale n fa corrispondere il quadruplo del suo successivo. Nella rappresentazione sagittale:

ℕ —f→ ℕ —g→ ℕ\
n —(+1)→ n + 1 —(·4)→ (n + 1) · 4

cioè

ℕ —g ∘ f→ ℕ\
n ⟶ (n + 1) · 4

Essendo le due funzioni definite sullo stesso insieme, esiste anche la funzione f ∘ g: ℕ → ℕ

ℕ —g→ ℕ —f→ ℕ\
n —(·4)→ 4n —(+1)→ 4n + 1

cioè

ℕ —f ∘ g→ ℕ\
n ⟶ 4n + 1

*[Scheda originale](/wp-content/uploads/2020/11/U9_ComposizioneDiRelazioni.jpg) (immagine).*
