
import { collectionCards } from './archive'

export function CollectionsPage() {
  return (
    <>
      <section className="hero">
        <div className="eyebrow">The archive / Collections</div>
        <h1>Collections.</h1>
        <p>
          Exploring the physical history of computing
          through archival photographs and the stories behind them.
        </p>
      </section>

      {collectionCards.map((collection) => (
        <section
          className="section collection-section"
          key={collection.id}
        >
          <div className="collection-heading">
            <span className="eyebrow">
              Collection / {collection.id}
            </span>
            <span className="metadata">
              {collection.exhibits.length} archival records
            </span>
          </div>

          <a
            className="collection-card"
            href={`/collections/${collection.slug}/`}
            aria-label={`Explore ${collection.title}`}
          >
            <div className="collection-image">
              <img
                src={collection.cover.image}
                alt={collection.cover.alt}
                width={collection.cover.width}
                height={collection.cover.height}
                loading="lazy"
              />
            </div>

            <div className="collection-details">
              <div className="metadata">
                {collection.cover.period} / {collection.cover.category}
              </div>

              <h2>{collection.title}</h2>
              <p>{collection.summary}</p>

              <span className="collection-action">
                Explore collection
                <span aria-hidden="true">↗</span>
              </span>
            </div>
          </a>
        </section>
      ))}
    </>
  )
}
