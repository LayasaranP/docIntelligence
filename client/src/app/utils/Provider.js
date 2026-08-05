"use client";

import { useState } from "react";
import {
  QueryClient,
  QueryClientProvider,
} from '@tanstack/react-query';
import { ThemeProvider } from "./ThemeContext";

const Provider = ({children}) => {

    const [queryClient] = useState( () => new QueryClient() );

    return (
    <ThemeProvider>
      <QueryClientProvider client={queryClient}>
         {children}
      </QueryClientProvider>
    </ThemeProvider>
  ) 
}

export default Provider;