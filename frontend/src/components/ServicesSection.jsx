import Reveal from './Reveal.jsx'
import celebrationPhotos from '../assets/tamil-celebration-reference.webp'

const services = [
  { title: 'Wedding Sappadu', text: 'The grand Tamil wedding feast served on a banana leaf with a variety of traditional dishes and sweets.', photo: [23, 8] },
  { title: 'Pongal Festival Food', text: 'Traditional offerings of Sakkarai Pongal and Ven Pongal, made during the harvest festival of Pongal.', photo: [403, 8] },
  { title: 'Temple Prasadam', text: 'Sacred and flavorful dishes like Puliyodarai, Chakkarai Pongal and Curd Rice, offered in Tamil Nadu temples.', photo: [786, 8] },
  { title: 'Seemantham (Valaikappu) Spread', text: 'Traditional sweets and snacks served during Seemantham (Valaikappu) functions.', photo: [23, 319] },
  { title: 'Karthigai Deepam Offerings', text: 'Traditional treats like Nei Appam, Pori and Ellu Urundai prepared for the Karthigai Deepam festival.', photo: [403, 319] },
  { title: 'Tamil Nadu Function Sweets', text: 'A delightful selection of traditional sweets commonly served at Tamil Nadu family functions and celebrations.', photo: [786, 319] },
]

export default function ServicesSection() {
  return (
    <section className="section section--paper" id="services">
      <div className="container">
        <div className="row align-items-end mb-5">
          <Reveal className="col-lg-8"><span className="eyebrow">Tamil food & traditions</span><h2 className="display-heading">A feast for <em>every celebration</em></h2></Reveal>
          <Reveal className="col-lg-4" delay="1"><p className="section-lead">From wedding sappadu to festival offerings, discover the traditional dishes that bring Tamil celebrations to the table.</p></Reveal>
        </div>
        <div className="event-grid">
          {services.map(({ title, text, photo: [x, y] }, index) => (
            <Reveal as="article" className={`event-card reveal--d${index % 3}`} key={title}>
              <div className="event-card__photo" aria-hidden="true">
                <img
                  src={celebrationPhotos}
                  alt=""
                  width="1153"
                  height="616"
                  loading="lazy"
                  style={{ '--photo-x': x, '--photo-y': y }}
                />
              </div>
              <div className="event-card__body">
                <span className="event-card__num" aria-hidden="true">{String(index + 1).padStart(2, '0')}</span>
                <h3 className="event-card__title">{title}</h3>
                <p className="event-card__text">{text}</p>
              </div>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  )
}
