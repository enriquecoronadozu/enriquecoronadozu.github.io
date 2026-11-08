// Original design tokens, shared across the site.
tailwind.config = {
      theme: {
        extend: {
          colors: {
            ink: '#16233F',          
            body: '#4B5568',         
            faint: '#8B93A3',        
            line: '#DDE2EC',         
            sky: '#4E9FD9',          
            lime: '#DCF34B',         
            blue: {
              DEFAULT: '#1173BC',    
              deep: '#0A5697',
              text: '#1B6FB5',       
            },
            cyan: '#A9EAFB',         
            cyanfill: '#BFF0FC',
            plum: {                  
              from: '#8A4B9B',
              via: '#7A3D8C',
              to: '#5F2D74',
            },
            mint: {
              DEFAULT: '#AEE8D4',    
              text: '#BDEFE1',       
              ink: '#123B33',
            },
            teal: {
              DEFAULT: '#14555A',    
              dark: '#0E4347',
            },
          },
          fontFamily: {
            sans: ['Inter', 'system-ui', 'sans-serif'],
            mono: ['"IBM Plex Mono"', 'ui-monospace', 'monospace'],
          },
          maxWidth: { site: '80rem' },
        }
      }
    }
