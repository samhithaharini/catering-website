export default function Footer() {
  return (
    <footer className="footer" id="footer"><div className="container"><div className="row g-4">
      <div className="col-lg-4"><span className="footer__brand"><span className="brand-mark" aria-hidden="true" />Sri Amuthan Catering</span><p className="footer__text">A boutique catering house and private-chef team crafting seasonal menus for the moments that matter.</p></div>
      <div className="col-6 col-lg-2"><h5>Explore</h5><ul className="footer__links">{[['Services', '/services'], ['Menu', '/menus'], ['Gallery', '/gallery']].map(([label, href]) => <li key={label}><a href={href}>{label}</a></li>)}</ul></div>
      <div className="col-6 col-lg-2"><h5>Occasions</h5><ul className="footer__links">{[['Weddings', '/services'], ['Corporate', '/services'], ['Private parties', '/services'], ['Get a quote', '/quote']].map(([label, href]) => <li key={label}><a href={href}>{label}</a></li>)}</ul></div>
      <div className="col-lg-4"><h5>Get in touch</h5><ul className="footer__contact"><li><span>Owner: N Vishakan</span></li><li><a href="tel:+917601050250">7601050250</a></li><li><span>Unjavelampatti, Pollachi</span></li></ul></div>
      </div><div className="footer__bottom"><span>© 2026 Sri Amuthan Catering. All rights reserved.</span></div></div></footer>
  )
}
