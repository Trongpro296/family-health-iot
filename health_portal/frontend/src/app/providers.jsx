import { useState } from 'react';
import { QueryClientProvider } from '@tanstack/react-query';
import { apiClient } from '../api/index.js';
import SessionProvider from './SessionProvider.jsx';
import { createAppQueryClient } from './queryClient.js';

export default function AppProviders({
  children,
  queryClient: providedQueryClient,
  client = apiClient,
  intents,
  sessionPollIntervalMs,
}) {
  const [queryClient] = useState(() => providedQueryClient || createAppQueryClient());

  return (
    <QueryClientProvider client={queryClient}>
      <SessionProvider
        client={client}
        intents={intents}
        sessionPollIntervalMs={sessionPollIntervalMs}
      >
        {children}
      </SessionProvider>
    </QueryClientProvider>
  );
}
