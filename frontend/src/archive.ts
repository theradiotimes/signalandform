
import collectionsData from '../../app/collections.json'
import exhibitsData from '../../app/exhibits.json'

export interface Reference {
  name: string
  url: string
}

export interface Exhibit {
  id: string
  slug: string
  title: string
  period: string
  category: string
  summary: string
  story: string[]
  image: string
  alt: string
  width: number
  height: number
  credit: string
  source: string
  license: string
  license_url: string
  references: Reference[]
}

export interface Collection {
  id: string
  slug: string
  title: string
  summary: string
  exhibits: string[]
}

export interface CollectionCard extends Collection {
  cover: Exhibit
}

export const exhibits: Exhibit[] = exhibitsData
export const collections: Collection[] = collectionsData

const exhibitsById = new Map(
  exhibits.map((exhibit) => [exhibit.id, exhibit]),
)

export function getCollectionExhibits(
  collection: Collection,
): Exhibit[] {
  return collection.exhibits.map((id) => {
    const exhibit = exhibitsById.get(id)

    if (!exhibit) {
      throw new Error(
        `Unknown exhibit "${id}" in collection "${collection.slug}"`,
      )
    }

    return exhibit
  })
}

export const collectionCards: CollectionCard[] =
  collections.map((collection) => {
    const cover = getCollectionExhibits(collection)[0]

    if (!cover) {
      throw new Error(
        `Collection "${collection.slug}" has no exhibits`,
      )
    }

    return {
      ...collection,
      cover,
    }
  })
