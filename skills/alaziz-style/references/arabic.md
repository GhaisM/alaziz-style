# The second language: Arabic, in this style

Read this when the user has said yes to an Arabic edition, or asks how it would be. Until then the skill only recommends it, in one sentence, and builds nothing.

**Contents:** how to go about it · say the thing, not the words · how place names are translated · tone · figures and money · direction · letters · the switch · before you say it is done

The measure is the best translated games and luxury houses: it must read as if it had been thought out in Arabic, not carried over. A stiff or mechanical sentence costs more of the exclusive feeling than a cheap picture does.

## How to go about it

1. Collect every text, also the ones that are easy to forget: `<title>`, description, link preview, `alt`, `aria-label`, placeholders, error messages, empty states, e-mails, dates, plurals.
2. **Show the names first.** Places, products, rooms, sections, buttons: one table with the original, what it really means or does, and your Arabic. Mark the ones you doubt. Names are taste, and the owner will want to change some; that is cheaper in a table than on a page. Change what they change everywhere, also in sentences, and use what their changes teach you on the rest.
3. Build it with all texts in one file, keyed by the original, so that a missing one can be found by a test.
4. Say honestly that an Arabic reader should look it over before it goes live, unless the owner reads Arabic.

## Say the thing, not the words

This holds for every text except the names of real places: buttons, headings, settings, features, rules, messages. **Never carry the words over.** Cover the original, ask *what happens here, what does the visitor see, what is in the picture?*, and write what an Arab host would call that. If the Arabic can be turned back into the English phrase word by word, it is not finished.

| Text | What it really is | So | Not |
|---|---|---|---|
| Roll the numbers | Two wheels are spun | لفّ العجلتين | تدوير الأرقام |
| The compass (a rule) | You may walk backwards | عكس السير | البوصلة |
| Bank loan (a rule) | A debt that waits | دَين مؤجّل | قرض مصرفي |
| Audit | Someone comes and searches | تفتيش | تدقيق الحسابات |
| Hostile takeover | Taken out of another's hands | انتزاع | استحواذ عدائي |
| First pick (a rule) | Laying a hand on land before the others | وضع اليد | الاختيار الأول |
| Other rules (a tab) | Small touches of one's own | لمسات خاصة | بنكهة مختلفة |
| Advanced settings | The rules in detail | تفاصيل القواعد | الإعدادات المتقدمة |
| Reset | Back to how it was | العودة إلى الأصل | إعادة الضبط |
| Starting balance | What you begin with | رأس المال | الرصيد الابتدائي |
| Sound effects | The sounds of this game | أصوات اللعبة | المؤثرات الصوتية |
| Offline (a player) | Not here now | غائب | غير متصل |

They are examples from one game, not a word list: find the words of this trade in the same way.

- **No loanwords, also when everyone uses them.** Bank is المصرف, not بنك; a bill is نفقات, not فاتورة; the internet is الشبكة, not الإنترنت; classic is الأصيل, not كلاسيكي. Choose the Arabic word from the start, and do not defend the loanword.
- **Indirect is not obscure.** The word must be understood at first sight by someone who has never seen the original. No old, learned or poetic word that needs explaining (الحِسبة for an audit, كبوة for a fall). Between a clever word and a clear one, take the clear one.
- **One meaning, one word.** When a word is chosen, change it in every sentence, message and screen-reader text, and see whether it now collides with another: if لفّة is a spin, a lap of the board must be called دورة.
- **Look at it in its place.** A new word is longer, shorter or taller than the old one. Check the largest button and the smallest label, on desktop and phone; a shadda can stick out over the edge.
- When the owner turns a word down, offer two or three new ones that start from what the thing does, and say in a few words why. Never offer a rejected word again.

## How place names are translated

A real name (a street, a farm, a town, a family) is the one thing that is not said freely. **It is translated by what the name really means, nearly word for word.** Look the origin up when it is hidden. Then:

| Rule | So | Not |
|---|---|---|
| Never the sound of a foreign name in Arabic letters | Kulåsgata (the street of the hill) → شارع الربوة | كولوس جاتا |
| Every part of the name comes along | Borregaard (the farm at the castle) → مزرعة القلعة; Sandesund (the sound of sand) → مضيق الرمال | a free nickname |
| Nothing is added | The Square → الساحة; Centre → المحور | سوق عكاظ, وسط البلد |
| The true meaning, not legends or famous places | Alvim (home of gravel) → أرض الحصى; a high narrow place → المضيق العالي | وادي عبقر, مضيق العُلا |
| The rich, familiar word before the neutral one | A leafy manor → الأيكة; a meadow → مرج الزرنب | البستان, الحقل |
| Real Arabic words for precious things, not loanwords | Onyx → جزع; topaz → ياقوت أصفر; aquamarine → زبرجد أزرق | أونيكس, توباز, أكوامارين |
| People and holy names as the Arab world knows them | St. Marie → مريم الصدّيقة | سانت ماري |
| Names that belong together share a word | Street, park and station of the hill: شارع الربوة, منتزه الربوة | a new word each time |
| A name with no meaning left | A well-known name with a similar sound | made-up syllables |

A brand that the owner has built is different: the name stays theirs. Offer Arabic letters for it as lettering, and ask.

On a small surface the short name stands alone (مريم الصدّيقة); in a sentence it says what it is (شارع مريم الصدّيقة), so that nobody "buys" a person or "opens" a saint.

## Tone

A host in his own majlis: warm, courteous, few words.

- **Speak to the reader in the polite plural** (مقعدكم محفوظ, هل ترغبون في الشراء؟), never in the bare singular, never with a gendered form.
- **Buttons are verbal nouns**: شراء، بيع، تأكيد، رجوع، إنهاء. Not commands. A welcome may be an invitation: تفضّلوا.
- **Other people without gender.** Turn the sentence so that the name comes last or after a noun: الفوز من نصيب {name} · دور {name} · مقدَّم من {name}.
- **Choose one world of words and stay in it.** A room for guests is المجلس, its lobby البهو, the one who invites المضيف. Find the words that fit this trade, not the dictionary's first.
- Plurals have more than two forms (one, two, 3–10, 11 and up): use `Intl.PluralRules('ar')`, or say it so that no plural is needed (المقاعد المحجوزة: 3 من 8).
- Arabic signs: ، ؛ ؟ and «…». A shadda or a vowel only where a word could be misread.

## Figures and money

- **Digits 0–9, always.** Never ٠١٢٣. With `Intl`: `new Intl.NumberFormat('ar-u-nu-latn')`, `new Intl.DateTimeFormat('ar-u-nu-latn-ca-gregory', …)`.
- **Real prices stay real.** The currency and the amount of a shop, a clinic or a hotel never change; only its name is written in Arabic. In a game or a made-up world the money may become riyal, with the same amounts.
- The Saudi riyal sign (U+20C1) stands to the left of the figure with a small space, as high as the figures, in one colour; never mirrored, turned or stretched. Many phones lack it: draw it as a small icon font or SVG after the central bank's official shape, with ريال for screen readers.
- Phone numbers, codes, e-mail addresses and formulas keep their own direction: `<bdi>` or `dir="ltr"`.

## Direction

`<html lang="ar" dir="rtl">`, set before the first paint, and logical properties everywhere (`margin-inline`, `inset-inline-start`, `text-align: start`). Then look at what should *not* turn:

- **Things keep their direction**: a game board, a map, a clock, number reels, a photo, a film, a logo, a musical instrument, a chart whose axis is a measure. Mirroring them is wrong, however easy it is. Set `direction: ltr` on the thing and `rtl` on the words inside it.
- Arrows that mean forward and back do turn. A play sign, a tick and a magnifying glass do not.
- Light still comes from the upper left; do not mirror rendered pictures. The words have moved to the other side, though, and the object that stood opposite them is now behind them: render that picture again with `--calm` on the new side (`evening` then moves its dish by itself), and choose it with `:dir(rtl)`.
- `text-align: left`, `left: 0`, `border-radius: 8px 0 0 8px`, `translateX(…)` and gradients at 90° are where it breaks. Search for them.

## Letters

Bundled, all under the Open Font License, each a partner of a Latin one: **Reem Kufi** beside Cinzel (names, short titles; Kufic, the oldest and most stately), **El Messiri** beside Fraunces (headings, buttons, figures), **Amiri** beside EB Garamond (text). In `alaziz.css` they already stand behind their partners and are fetched only when a page has Arabic letters.

- **Never `letter-spacing`.** It tears joined letters apart. A longer word is made with a kashida (ـ), sparingly.
- There are no capitals. Weight, size and Kufic do that work.
- Arabic looks smaller at the same size: 6–12 % larger, line height 1.7–1.9 in text and about 1.5 in headings.
- Dots, hamza and madda stand high and low. `overflow: hidden` on a line, or a tight line height, cuts them; the letters then change meaning.
- No false bold and no slanted text (`font-synthesis: none`). Emphasis is weight or colour.
- **A name in chiselled gold.** Blender cannot join Arabic, so the browser draws the shape first:

```bash
node S/look.mjs letters "مطعم الجمر" --out letters.png             # Reem Kufi; --font for another, --weight .02 for thicker joints, --space for air between words
bash S/render.sh "chisel --mask letters.png --out name-ar.webp --size 1200"
```

Every picture with words in it needs an Arabic twin. Look for letters in icons and signs too: `?` becomes `؟`.

## The switch

One small button in the corner that carries the *other* language's own name in its own letters: «العربية» on the first page, «Norsk» or «English» on the Arabic one. No flags. The choice is remembered, and a link can carry it (`?lang=ar`), so a shared link opens in Arabic, with an Arabic preview. The same address, the same place on the page, nothing typed is lost. For search engines, `hreflang` on both.

## Before you say it is done

`look.mjs check <arabic page>` finds torn letters, wrong direction, cut dots, eastern digits and texts that were left behind. Then:

- One sheet of both languages, desktop and phone. They should feel like the same house, neither like the copy.
- `look.mjs same` with the same steps: the behaviour is untouched.
- A test that walks through all texts and stops at the first one without Arabic.
- Search the texts for loanwords and for phrases that can be turned back word by word. List what you find for the owner, with a suggestion for each.
- Read every sentence once more, aloud in your head, as the guest. Whatever sounds translated, say again.
