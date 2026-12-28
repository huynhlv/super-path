import MemberNotFound from './(member)/not-found'

/** For addresses that match no page, which are outside the member layout. */
export default function NotFound() {
  return (
    <main className="mx-auto max-w-xl px-4 py-16">
      <MemberNotFound />
    </main>
  )
}
