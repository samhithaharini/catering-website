import CallToActionSection from '../components/CallToActionSection.jsx'
import PackagesSection from '../components/PackagesSection.jsx'
import PageLayout from '../components/PageLayout.jsx'
import QuoteSection from '../components/QuoteSection.jsx'

export default function MenusPage() {
  return (
    <PageLayout isMenusPage title="Daily Menu & Catering Orders — Sri Amuthan Catering">
      <header className="page-head">
        <div className="page-head__bg"><img src="/img/menus-tamil-spread.webp" alt="" width="2158" height="729" fetchPriority="high" /></div>
        <div className="container page-head__inner" id="full-menus"><p className="crumb"><a href="/">Home</a> / Menu</p><h1 className="page-head__title">Our daily <em>menu</em></h1><p className="section-lead">Fresh rice dishes, snacks and full meal orders from Sri Amuthan Catering in Unjavelampatti, Pollachi.</p></div>
      </header>
      <main id="main">
        <PackagesSection />
        <QuoteSection />
        <CallToActionSection
          eyebrow="Meal bookings"
          heading="Ready to place"
          emphasis="an order?"
          text="Contact us for meal bookings and bulk orders."
          background={{ src: '/img/meal-booking-banner.webp', width: 2160, height: 720 }}
        />
      </main>
    </PageLayout>
  )
}
