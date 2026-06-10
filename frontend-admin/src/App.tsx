import { createBrowserRouter, RouterProvider, Navigate, Outlet, Link, useLocation } from "react-router"
import { QueryClient, QueryClientProvider } from "@tanstack/react-query"
import { ReactQueryDevtools } from "@tanstack/react-query-devtools"
import { AuthProvider, useAuth } from "@/hooks/useAuth"
import { Login } from "@/pages/Login"
import { Dashboard } from "@/pages/Dashboard"
import { Documents } from "@/pages/Documents"
import { Chat } from "@/pages/Chat"
import { Toaster } from "@/components/ui/sonner"
import {
  LayoutDashboard,
  FileText,
  MessageSquare,
  LogOut,
} from "lucide-react"
import { Button } from "@/components/ui/button"

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5_000,
      retry: 1,
    },
  },
})

function ProtectedLayout() {
  const { isAuthenticated, logout } = useAuth()
  const location = useLocation()

  if (!isAuthenticated) return <Navigate to="/login" replace />

  const navItems = [
    { path: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
    { path: "/documents", label: "Documents", icon: FileText },
    { path: "/chat", label: "Chat", icon: MessageSquare },
  ]

  return (
    <div className="flex h-screen">
      <aside className="w-64 border-r flex flex-col">
        <div className="p-4 border-b">
          <h1 className="text-xl font-bold">Quaestio</h1>
        </div>
        <nav className="flex-1 p-2 flex flex-col gap-1">
          {navItems.map((item) => {
            const Icon = item.icon
            const isActive = location.pathname === item.path
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`flex items-center gap-3 px-3 py-2 rounded-md text-sm ${
                  isActive ? "bg-muted font-medium" : "hover:bg-muted/50"
                }`}
              >
                <Icon className="h-4 w-4" />
                {item.label}
              </Link>
            )
          })}
        </nav>
        <div className="p-2 border-t">
          <Button variant="ghost" className="w-full justify-start gap-3" onClick={logout}>
            <LogOut className="h-4 w-4" />
            Sign Out
          </Button>
        </div>
      </aside>
      <main className="flex-1 overflow-auto p-6">
        <Outlet />
      </main>
    </div>
  )
}

const router = createBrowserRouter([
  { path: "/login", element: <Login /> },
  {
    path: "/",
    element: <ProtectedLayout />,
    children: [
      { index: true, element: <Navigate to="/dashboard" replace /> },
      { path: "dashboard", element: <Dashboard /> },
      { path: "documents", element: <Documents /> },
      { path: "chat", element: <Chat /> },
    ],
  },
])

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <RouterProvider router={router} />
        <Toaster />
      </AuthProvider>
      <ReactQueryDevtools initialIsOpen={false} />
    </QueryClientProvider>
  )
}
