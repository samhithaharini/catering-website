import Reveal from './Reveal.jsx'

const dietaryOptions = [
  ['Vegetarian sappadu', 'Plan a traditional banana-leaf meal with rice, vegetable sides, appalam and sweets.'],
  ['Dietary requests', 'Share any food allergies or dietary restrictions when you enquire so we can discuss ingredients and suitable dishes.'],
  ['Menus for traditional celebrations', 'Choose dishes for your occasion, from wedding sappadu and Pongal offerings to Seemantham sweets and snacks.'],
]

export default function DietarySection() {
  return (
    <section className="section section--paper" id="dietary"><div className="container">
      <div className="text-center mb-5 reveal in">
        <span className="eyebrow eyebrow--center">Sri Amuthan Catering</span>
        <h2 className="display-heading">Traditional menus for <em>your guests</em></h2>
        <p className="section-lead mx-auto text-center">Tell us what you’re celebrating, which dishes your family looks forward to, and what your guests need from the menu.</p>
      </div>
      <div className="diet-note">{dietaryOptions.map(([title, text]) => <Reveal className="diet-note__card" key={title}><h3 className="diet-note__title">{title}</h3><p className="diet-note__text">{text}</p></Reveal>)}</div>
    </div></section>
  )
}
