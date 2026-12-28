'use client'

import { useState } from 'react'
import type { Transaction, TransactionCategory } from '../types'
import { TransactionFilter } from './TransactionFilter'
import { TransactionTable } from './TransactionTable'

export function Transactions({ transactions }: { transactions: Transaction[] }) {
  const [category, setCategory] = useState<TransactionCategory | ''>('')
  const visible = category
    ? transactions.filter((tx) => tx.category === category)
    : transactions

  return (
    <section className="space-y-4">
      <TransactionFilter category={category} onCategoryChange={setCategory} />
      <TransactionTable transactions={visible} />
    </section>
  )
}
