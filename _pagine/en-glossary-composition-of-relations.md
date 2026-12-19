---
title: "Composition of relations"
permalink: "/en/glossary/composition-of-relations/"
lang: en
ref: glossario-composizione-di-relazioni
sezione_di: /en/general-glossary/
---
Given two [relations](/en/glossary/relation/)

*R*: A → B  and  *S*: C → D

when the arrival set B of relation *R* is included in the starting set C of relation *S*, we can build a new relation from A to D containing the pairs (a, d) such that (a, b) ∈ *R* and (b, d) ∈ *S*.

This relation is called the **composite relation** of *R* and *S* and is written ***S* ∘ *R***.

A few examples help to clarify the concept.

a) Let A be a set of people, B the set of Italian provinces and C the set of Italian regions. Consider the following relations:

- *R*: A → B, ‘a was born in province b’
- *S*: B → C, ‘b is a province of region c’

The two relations *R* and *S* link the elements of A and C in a ‘natural’ way: we can say that person a is related to region c if they were born in one of the provinces of region c. The composite relation *S* ∘ *R*: A → C is ‘… was born in the region …’.

b) Consider the functions:

- f: ℕ → ℕ such that f(n) = n + 1
- g: ℕ → ℕ such that g(n) = n · 4

The composite function g ∘ f is the one that maps each natural number n to four times its successor. In the [arrow representation](/en/glossary/arrow-representation/):

ℕ —f→ ℕ —g→ ℕ\
n —(+1)→ n + 1 —(·4)→ (n + 1) · 4

that is

ℕ —g ∘ f→ ℕ\
n ⟶ (n + 1) · 4

Since the two functions are defined on the same set, there is also the function f ∘ g: ℕ → ℕ

ℕ —g→ ℕ —f→ ℕ\
n —(·4)→ 4n —(+1)→ 4n + 1

that is

ℕ —f ∘ g→ ℕ\
n ⟶ 4n + 1

*Translated from the Italian entry, which transcribes [the original sheet](/wp-content/uploads/2020/11/U9_ComposizioneDiRelazioni.jpg) (image, in Italian).*
