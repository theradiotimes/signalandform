import { useState } from 'react'
import { Link, useParams } from 'react-router'
import {
  collections,
  getCollectionExhibits,
  type Exhibit,
} from './archive'
import { ArchiveLightbox } from './ArchiveLightbox'

export function ExhibitPage() {
  const { slug } = useParams<{ slug: string }>()

  const collection = collections.find(
    (item) => item.slug === slug,
  )
  const [activeExhibit, setActiveExhibit] = useState<Exhibit | null>(null)
  if (!collection) {
    return (
      <section className="hero">
        <div className="eyebrow">Archive / Not found</div>
        <h1>Collection not found.</h1>
        <Link className="text-link" to="/collections/">
          ← Back to collections
        </Link>
      </section>
    )
  }

  const exhibits = getCollectionExhibits(collection)

  return (
    <>
      <section className="hero exhibit-hero">
        <div className="eyebrow">
          The archive / {collection.id}
        </div>

        <h1>{collection.title}.</h1>
        <p>{collection.summary}</p>
      </section>

      <nav
        className="exhibit-navigation"
        aria-label="Exhibits in this collection"
      >
        <div className="eyebrow">In this collection</div>

        <ol className="exhibit-navigation-list">
          {exhibits.map((exhibit) => (
            <li key={exhibit.id}>
              <a href={`#exhibit-${exhibit.id}`}>
                <span className="metadata">{exhibit.id}</span>
                <span>{exhibit.title}</span>
                <span aria-hidden="true">↓</span>
              </a>
            </li>
          ))}
        </ol>
      </nav>

      {exhibits.map((exhibit, index) => (
        <article
          key={exhibit.id}
          id={`exhibit-${exhibit.id}`}
          className={
            index % 2 === 1
              ? 'exhibit-entry exhibit-entry-reverse'
              : 'exhibit-entry'
          }
        >
          <div className="exhibit-entry-heading">
            <span className="eyebrow">
              Exhibit / {exhibit.id}
            </span>

            <span className="metadata">
              {exhibit.period} / {exhibit.category}
            </span>
          </div>

          <h2 className="exhibit-entry-title">
            {exhibit.title}
          </h2>

          <div className="exhibit-entry-layout">
            <figure className="exhibit-entry-figure">
                <button
                    type="button"
                    className="exhibit-image-button"
                    onClick={() => setActiveExhibit(exhibit)}
                    aria-label={`Examine photograph: ${exhibit.title}`}
                >
                <img
                  src={exhibit.image}
                  alt={exhibit.alt}
                  width={exhibit.width}
                  height={exhibit.height}
                  loading="lazy"
                />

                <span
                  className="exhibit-image-hint"
                  aria-hidden="true"
                >
                  <span>View larger</span>
                  <span>↗</span>
                </span>
              </button>

              <figcaption className="exhibit-caption">
                <span className="exhibit-caption-credit">
                  {exhibit.credit}
                </span>

                <span className="exhibit-caption-links">
                  <a
                    href={exhibit.source}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    Original photograph
                  </a>

                  <span aria-hidden="true"> / </span>

                  <a
                    href={exhibit.license_url}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    {exhibit.license}
                  </a>
                </span>
              </figcaption>
            </figure>

            <div className="exhibit-entry-text">
              <p className="exhibit-entry-summary">
                {exhibit.summary}
              </p>

              {exhibit.story.map((paragraph, paragraphIndex) => (
                <p key={paragraphIndex}>{paragraph}</p>
              ))}

              {exhibit.references.length > 0 && (
                <div className="exhibit-entry-references">
                  <div className="eyebrow">Further reading</div>

                  {exhibit.references.map((reference) => (
                    <a
                      key={reference.url}
                      className="text-link"
                      href={reference.url}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      {reference.name} →
                    </a>
                  ))}
                </div>
              )}
            </div>
          </div>
        </article>
      ))}

      <nav
        className="exhibit-return"
        aria-label="Back to collections"
      >
        <Link className="text-link" to="/collections/">
          ← Back to collections
        </Link>
      </nav>

      {activeExhibit && (
        <ArchiveLightbox
          exhibit={activeExhibit}
          onClose={() => setActiveExhibit(null)}
        />
      )}
    </>
  )
}
