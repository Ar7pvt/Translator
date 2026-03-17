import { render, screen } from "@testing-library/react"
import { describe, it, expect } from "vitest"
import App from "../App"

describe("App", () => {
  it("renders without crashing", () => {
    render(<App />)
    expect(screen.getByText(/Voice Language Translator/i)).toBeInTheDocument()
  })

  it("displays source and target language selectors", () => {
    render(<App />)
    expect(screen.getByLabelText(/Source language/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/Target language/i)).toBeInTheDocument()
  })

  it("displays record button", () => {
    render(<App />)
    expect(screen.getByLabelText(/Start recording/i)).toBeInTheDocument()
  })
})
