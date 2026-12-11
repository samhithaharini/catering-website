const defaultBackground = { src: '/img/hero-table.jpg', width: 1920, height: 900 }

export default function CallToActionSection({ eyebrow, heading, emphasis, text, background }) {
  const { src, width, height } = background ?? defaultBackground

  return (
    <section className="section cta-band" id="cta">
      <div className={background ? 'cta-band__bg cta-band__bg--quote' : 'cta-band__bg'}>
        <img src={src} alt="" width={width} height={height} loading="lazy" />
      </div>
      <div className="container cta-band__inner"><div className="row align-items-center g-4">
        <div className="col-lg-8 reveal in"><span className="eyebrow">{eyebrow}</span><h2 className="cta-band__title">{heading} <em>{emphasis}</em></h2><p className="cta-band__text">{text}</p></div>
        <div className="col-lg-4 text-lg-end"><a className="btn btn-amutham btn-lg" href="/quote">Request a quote</a></div>
      </div></div>
    </section>
  )
}
