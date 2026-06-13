import { FileText, Home, MessageCircle } from "lucide-react";

export const navItems = [
  { to: "/dashboard", label: "Dashboard", icon: Home },
  { to: "/documents", label: "Documents", icon: FileText },
  { to: "/chat", label: "Chat", icon: MessageCircle },
];

export const groupedNavItems = Object.groupBy(navItems, ({ to }) => to);
